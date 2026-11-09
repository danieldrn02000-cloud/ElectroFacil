import base64
from hashlib import sha256
import hmac
import json
import re
import secrets

from cryptography.fernet import Fernet, InvalidToken
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError
from app.domain.ports.pedido.credenciales_recoleccion import CredencialesRecoleccion


# Cifrado autenticado para volver a mostrar los códigos únicamente a su propietario.
class CredencialesRecoleccionSeguras(CredencialesRecoleccion):
    #constuctor recibe REGISTRATION_CODE_SECRET y exige al menos 32 caracteres
    def __init__(self, secreto):
        if len(secreto) < 32:
            raise RuntimeError('Configura REGISTRATION_CODE_SECRET con al menos 32 caracteres.')
        #clave y cifrado
        self.clave = sha256(('electrofacil:recoleccion:v1:' + secreto).encode()).digest()
        self.cifrado = Fernet(base64.urlsafe_b64encode(self.clave))

    #recibe pedido_id y codigo y los hashea
    def _codigo_hash(self, pedido_id, codigo):
        return hmac.new(self.clave, f'codigo:{pedido_id}:{codigo}'.encode(), sha256).hexdigest()

    #generacion de dos pruebas distintas
    def generar(self, pedido_id):
        #genera token y codigo
        token = secrets.token_urlsafe(32)
        codigo = f'{secrets.randbelow(1000000):06d}'
        datos = json.dumps({'pedido': pedido_id, 'token': token, 'codigo': codigo}).encode()
        #devuelve tres valores para guardar en el pedido
        return {'token_recoleccion_hash': sha256(token.encode()).hexdigest(),
            'codigo_recoleccion_hash': self._codigo_hash(pedido_id, codigo),
            'recoleccion_cifrada': self.cifrado.encrypt(datos).decode()}

    def revelar(self, cifrado, pedido_id):
        try:
            datos = json.loads(self.cifrado.decrypt(cifrado.encode())) #desencripta
            
            if datos['pedido'] != pedido_id: raise ValueError('Pedido distinto.')
            return {'codigo': datos['codigo'], 'contenido_qr': f"electrofacil:recoger:{pedido_id}:{datos['token']}"}
        except (InvalidToken, ValueError, KeyError, TypeError) as error:
            raise RuntimeError('No se pudieron recuperar los códigos de recolección. Revisa el secreto del servidor.') from error

    # Una sola prueba de identidad por solicitud, siempre ligada al pedido seleccionado.
    def verificar(self, pedido_id, tipo, valor, token_hash, codigo_hash, password_hash=None):
        if tipo == 'qr':
            return bool(token_hash and re.fullmatch(r'[A-Za-z0-9_-]{43}', valor)
                and hmac.compare_digest(sha256(valor.encode()).hexdigest(), token_hash))
        
        if tipo == 'codigo':
            return bool(codigo_hash and re.fullmatch(r'[0-9]{6}', valor)
                and hmac.compare_digest(self._codigo_hash(pedido_id, valor), codigo_hash))
        
        if tipo == 'password' and password_hash:
            try: return PasswordHash.recommended().verify(valor, password_hash)
            except (UnknownHashError, ValueError): return False
        return False
