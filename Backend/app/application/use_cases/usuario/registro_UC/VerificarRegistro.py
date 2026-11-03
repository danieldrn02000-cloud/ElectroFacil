from datetime import datetime, timedelta, timezone
from hashlib import sha256
import hmac
import secrets
import unicodedata

from pwdlib import PasswordHash

from app.domain.validators.registro_cliente import validar_registro_cliente
from app.domain.entities.usuario.sesiones_usuarios import SesionUsuario
from app.domain.ports.usuario.registro_repository import RegistroRepository
from app.domain.ports.miscelaneos.correo_registro import CorreoRegistro


# Coordina validación, hash de contraseña, generación del código, correo y confirmación.
class VerificarRegistro:
    def __init__(self, repositorio: RegistroRepository, correo: CorreoRegistro, secreto: str):
        if len(secreto) < 32:
            raise RuntimeError("Configura REGISTRATION_CODE_SECRET con al menos 32 caracteres.")
        self.repo = repositorio
        self.correo = correo
        self.secreto = secreto.encode()

    def _hash(self, token):
        return sha256(token.encode()).hexdigest()

    #codigicacion del codigo
    def _codigo_hash(self, datos, codigo):
        mensaje = f"{datos['registro']}:{datos['correo']}:{codigo}".encode()
        return hmac.new(self.secreto, mensaje, sha256).hexdigest()

    # Conservar únicamente la contraseña derivada antes de cualquier envío.
    def solicitar(self, datos):
        datos = dict(datos)
        for campo in ["nombre", "apellidos"]:
            datos[campo] = unicodedata.normalize("NFC", datos[campo].strip())

        datos["correo"] = datos["correo"].strip().lower()
        validar_registro_cliente(datos["registro"], datos["nombre"], datos["apellidos"], datos["correo"])

        password = datos["password_hash"]
        if not 8 <= len(password) <= 128 or not any(c.isalpha() for c in password) or not any(c in "0123456789" for c in password):
            raise ValueError("La contraseña requiere de 8 a 128 caracteres, al menos una letra y un número.")
        
        datos["password_hash"] = PasswordHash.recommended().hash(password)
        token = secrets.token_urlsafe(32)
        return self._enviar(datos, token), token

    def _enviar(self, datos, token, token_anterior=None):
        codigo = f"{secrets.randbelow(1000000):06d}" #generacion del codigo
        ahora = datetime.now(timezone.utc)

        pendiente, notificacion_id, clave = self.repo.preparar(
            datos, self._hash(token), self._codigo_hash(datos, codigo), ahora, token_anterior,
        )
        enviado = True
        try:
            self.correo.enviar_codigo(pendiente.correo, codigo, clave)
        except Exception:
            # Registrar el fallo sin exponer excepciones del proveedor ni secretos al navegador.
            enviado = False

        self.repo.resultado_correo(notificacion_id, enviado, datetime.now(timezone.utc))
        return {
            **self._publico(pendiente), "enviado": enviado,
            "mensaje": "Código enviado. Revisa tu correo." if enviado else
                      "No se pudo enviar el correo. Espera un minuto y usa Reenviar código.",
        }

    def _publico(self, pendiente):
        if pendiente.consumido_en:
            raise ValueError("Este registro ya fue confirmado. Inicia sesión.")
        return {
            "correo": pendiente.correo, "expira_en": pendiente.expira_en,
            "reenviar_en": pendiente.ultimo_envio_en + timedelta(seconds=60),
        }

    def obtener(self, token):
        pendiente = self.repo.obtener(self._hash(token))
        enviado = self.repo.estado_correo(pendiente.id) == "enviado"
        return {
            **self._publico(pendiente), "enviado": enviado,
            "mensaje": "" if enviado else "No se pudo enviar el correo. Usa Reenviar código cuando esté disponible.",
        }

    def reenviar(self, token):
        pendiente = self.repo.obtener(self._hash(token))
        if pendiente.consumido_en:
            raise ValueError("Este registro ya fue confirmado. Inicia sesión.")
        return self._enviar(pendiente.datos, token, self._hash(token))

    # El repositorio confirma usuario, sesión, consumo y notificaciones en una transacción.
    def confirmar(self, token, codigo):
        pendiente = self.repo.obtener(self._hash(token))

        if pendiente.consumido_en:
            raise ValueError("Este código ya fue utilizado. Inicia sesión.")
        
        ahora = datetime.now(timezone.utc)
        original = secrets.token_urlsafe(32)
        sesion = SesionUsuario(
            usuario_registro=pendiente.registro, token_hash=self._hash(original),
            expira_en=ahora + timedelta(days=30), tipo_sesion="cliente",
            ultima_actividad_en=ahora, creado_en=ahora,
        )
        
        resultado = self.repo.confirmar(
            self._hash(token), self._codigo_hash(pendiente.datos, codigo), ahora, sesion,
        )
        return resultado, original
