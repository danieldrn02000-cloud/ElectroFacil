from datetime import datetime, timedelta, timezone
from hashlib import sha256
import hmac
import re
import secrets
import unicodedata

from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError
from app.domain.ports.usuario.cuenta_repository import CuentaRepository
from app.domain.ports.miscelaneos.correo_registro import CorreoRegistro
from app.domain.validators.registro_cliente import validar_registro_cliente
from app.domain.validators.contrasena import validar_contrasena
from app.domain.entities.usuario.registro_pendiente import RegistroPendiente


# Pruebas de autoridad independientes: el código de un propósito no sirve para otro.
class GestionarCuenta:
    def __init__(self, repo: CuentaRepository, correo: CorreoRegistro, secreto: str):
        if len(secreto) < 32:
            raise RuntimeError("Configura REGISTRATION_CODE_SECRET.")
        self.repo, self.correo, self.secreto = repo, correo, secreto.encode()

    def _hash(self, valor):
        return sha256(valor.encode()).hexdigest()

    def _codigo_hash(self, pendiente, codigo):
        texto = f"{pendiente.registro}:{pendiente.correo}:{codigo}"
        if pendiente.proposito != "registro":
            texto = f"{pendiente.proposito}:{pendiente.actor_registro}:{texto}"
        return hmac.new(self.secreto, texto.encode(), sha256).hexdigest()

    def solicitar_alta(self, datos, actor):
        if actor.rol != "administrador":
            raise PermissionError("Solo el administrador puede añadir usuarios.")
        datos = dict(datos)
        for campo in ["nombre", "apellidos"]:
            datos[campo] = unicodedata.normalize("NFC", datos[campo].strip())
            if not datos[campo] or not all(c.isalpha() or c == " " for c in datos[campo]):
                raise ValueError("Nombre y apellidos deben contener letras y espacios.")
        datos["correo"] = datos["correo"].strip().lower()
        if datos["rol"] not in {"cliente", "trabajador", "administrador"}:
            raise ValueError("Selecciona un rol válido.")
        if datos["registro"] <= 0 or not re.fullmatch(r"[^@\s]+@ceti\.mx", datos["correo"]):
            raise ValueError("Introduce un registro válido y un correo institucional @ceti.mx.")
        if datos["rol"] == "cliente":
            validar_registro_cliente(datos["registro"], datos["nombre"], datos["apellidos"], datos["correo"])
        validar_contrasena(datos["password_hash"])
        datos["password_hash"] = PasswordHash.recommended().hash(datos["password_hash"])
        return self._solicitar(datos, "alta_usuario", actor.registro, actor.correo)

    def solicitar_recuperacion(self, registro):
        usuario = self.repo.usuario(registro)
        activo = usuario and usuario["estado"] == "activo"
        datos = {"registro": registro, "correo": usuario["correo"] if activo else "",
                 "password_ref": self._hash(usuario["password_hash"]) if activo else ""}
        return self._solicitar(datos, "recuperar_password", None, datos["correo"])

    def _solicitar(self, datos, proposito, actor_registro, destinatario):
        # La entidad sirve para vincular HMAC a propósito, autor, objetivo y destinatario.
        ahora = datetime.now(timezone.utc)
        pendiente = RegistroPendiente("", datos["registro"], destinatario, datos, "", "", ahora, ahora, ahora,
                                     proposito=proposito, actor_registro=actor_registro)
        token = secrets.token_urlsafe(32)
        return self._enviar(pendiente, token), token

    def _enviar(self, pendiente, token, anterior=None):
        codigo = f"{secrets.randbelow(1000000):06d}"
        valor, notificacion, clave = self.repo.preparar(
            pendiente.datos, self._hash(token), self._codigo_hash(pendiente, codigo), datetime.now(timezone.utc),
            anterior, pendiente.proposito, pendiente.actor_registro, pendiente.correo,
        )
        enviado = self._correo(valor, codigo, clave, notificacion)
        return {**self._publico(valor), "enviado": enviado,
                "mensaje": self._mensaje(valor, enviado)}

    def _correo(self, pendiente, codigo, clave, notificacion):
        if not notificacion:
            return True  # No revelar si un registro tiene una cuenta activa.
        enviado = True
        try:
            self.correo.enviar_codigo(pendiente.correo, codigo, clave, pendiente.proposito)
        except Exception:
            enviado = False
        self.repo.resultado_correo(notificacion, enviado, datetime.now(timezone.utc))
        return enviado

    def _mensaje(self, pendiente, enviado):
        if not enviado:
            return "No se pudo enviar el correo. Usa Reenviar código cuando esté disponible."
        if pendiente.proposito == "recuperar_password":
            return "Si el registro corresponde a una cuenta activa, enviamos un código a su correo."
        return "Código enviado al correo del administrador que está realizando el alta."

    def _publico(self, pendiente):
        return {"proposito": pendiente.proposito,
                "descripcion": f"Crear usuario {pendiente.datos.get('nombre', '')} con rol {pendiente.datos.get('rol', '')}." if pendiente.proposito == "alta_usuario" else "",
                "correo": "la cuenta asociada a tu registro" if pendiente.proposito == "recuperar_password" else pendiente.correo,
                "expira_en": pendiente.expira_en, "reenviar_en": pendiente.ultimo_envio_en + timedelta(seconds=60)}

    def _pendiente(self, token, proposito, actor=None):
        pendiente = self.repo.obtener(self._hash(token))
        if pendiente.proposito != proposito or pendiente.consumido_en:
            raise ValueError("Esta solicitud ya no está disponible o corresponde a otra operación.")
        if proposito == "alta_usuario" and (not actor or actor.rol != "administrador" or actor.registro != pendiente.actor_registro):
            raise PermissionError("Esta solicitud pertenece a otro administrador.")
        return pendiente

    def obtener(self, token, proposito, actor=None):
        pendiente = self._pendiente(token, proposito, actor)
        enviado = not pendiente.correo or self.repo.estado_correo(pendiente.id) == "enviado"
        return {**self._publico(pendiente), "enviado": enviado, "mensaje": self._mensaje(pendiente, enviado)}

    def reenviar(self, token, proposito, actor=None):
        pendiente = self._pendiente(token, proposito, actor)
        if pendiente.verificado_en:
            raise ValueError("El código ya fue validado. Continúa con la nueva contraseña.")
        return self._enviar(pendiente, token, self._hash(token))

    def confirmar_alta(self, token, codigo, actor):
        pendiente = self._pendiente(token, "alta_usuario", actor)
        return self.repo.confirmar_alta(self._hash(token), self._codigo_hash(pendiente, codigo), datetime.now(timezone.utc), actor)

    def verificar_recuperacion(self, token, codigo):
        pendiente = self._pendiente(token, "recuperar_password")
        autorizacion = secrets.token_urlsafe(32)
        self.repo.verificar_recuperacion(self._hash(token), self._codigo_hash(pendiente, codigo), self._hash(autorizacion), datetime.now(timezone.utc))
        return autorizacion

    def obtener_autorizacion(self, autorizacion):
        pendiente = self.repo.obtener_recuperacion(self._hash(autorizacion), datetime.now(timezone.utc))
        return {"autorizado": True, "expira_en": pendiente.recuperacion_expira_en}

    def restablecer(self, autorizacion, nueva):
        validar_contrasena(nueva)
        token = secrets.token_urlsafe(32)
        resultado = self.repo.restablecer(self._hash(autorizacion), PasswordHash.recommended().hash(nueva), self._hash(token), datetime.now(timezone.utc))
        return resultado, token

    def cambiar_password(self, registro, actual, nueva, sesion):
        validar_contrasena(nueva)
        usuario = self.repo.usuario(registro)
        try:
            valido = usuario and PasswordHash.recommended().verify(actual, usuario["password_hash"])
        except UnknownHashError:
            valido = False
        if not valido:
            raise ValueError("La contraseña actual es incorrecta.")
        if actual == nueva:
            raise ValueError("La nueva contraseña debe ser diferente de la actual.")
        self.repo.cambiar_password(registro, usuario["password_hash"], PasswordHash.recommended().hash(nueva), self._hash(sesion), datetime.now(timezone.utc))
        return {"mensaje": "Contraseña actualizada. Se cerraron las demás sesiones."}

    def reintentar_notificacion(self, notificacion_id, actor):
        pendiente = self.repo.para_notificacion(notificacion_id, actor)
        codigo = f"{secrets.randbelow(1000000):06d}"
        valor, clave = self.repo.preparar_reintento(notificacion_id, pendiente.token_hash, self._codigo_hash(pendiente, codigo), datetime.now(timezone.utc), actor)
        enviado = self._correo(valor, codigo, clave, notificacion_id)
        return {"enviado": enviado, "mensaje": "Código nuevo enviado." if enviado else "El envío volvió a fallar. Revisa la configuración de correo."}
