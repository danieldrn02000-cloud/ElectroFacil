from datetime import timedelta
from hashlib import sha256
from hmac import compare_digest
from uuid import uuid4

from app.adapters.outbound.repositories.usuario.postgres_registro_repository import PostgresRegistroRepository, entidad, aplicar
from app.domain.ports.usuario.cuenta_repository import CuentaRepository
from app.infrastructure.database.models.usuario.registro_pendiente_model import RegistroPendienteModel as Modelo
from app.infrastructure.database.models.usuario.usuario import UsuarioModel
from app.infrastructure.database.models.usuario.sesiones_usuarios_model import SesionUsuarioModel
from app.infrastructure.database.models.miscelaneos.notificaciones_model import NotificacionModel
from app.domain.policies.estado_usuario import fecha_actual_mexico, suspension_vencida
from app.adapters.outbound.repositories.usuario.postgres_usuario_repository import PostgresRepository as UsuariosRepository


# Transacciones de cuenta: comprobar autoridad, consumir prueba y modificar datos juntos.
class PostgresCuentaRepository(PostgresRegistroRepository, CuentaRepository):
    def usuario(self, registro):
        usuario = self.db.get(UsuarioModel, registro)
        # Una cuenta cuya suspensión venció también puede recuperar una contraseña olvidada.
        if usuario and suspension_vencida(usuario, fecha_actual_mexico()):
            UsuariosRepository(self.db).habilitar_suspension_vencida(registro, fecha_actual_mexico())
            usuario = self.db.get(UsuarioModel, registro)
        return {c.name: getattr(usuario, c.name) for c in UsuarioModel.__table__.columns} if usuario else None

    def _pendiente(self, token_hash):
        pendiente = self.db.query(Modelo).filter_by(token_hash=token_hash).populate_existing().with_for_update().one_or_none()
        if pendiente is None:
            raise ValueError("La solicitud ya no está disponible. Solicita un código nuevo.")
        return pendiente

    def _verificar(self, modelo, codigo_hash, ahora):
        valor = entidad(modelo)
        if valor.verificado_en:
            raise ValueError("Este código ya fue validado. Continúa con la nueva contraseña.")
        
        try:
            valor.verificar(codigo_hash, ahora)
        except ValueError:
            aplicar(modelo, valor)
            self.db.commit()  # Los intentos fallidos no se pierden al devolver el error HTTP.
            raise
        return valor

    def _actor(self, pendiente, actor):
        if pendiente.proposito == "alta_usuario":
            usuario = self.db.get(UsuarioModel, actor.registro)
            if pendiente.actor_registro != actor.registro or not usuario or usuario.rol != "administrador" or usuario.estado != "activo":
                raise PermissionError("Solo el administrador que solicitó el alta puede confirmar esta operación.")

    def confirmar_alta(self, token_hash, codigo_hash, ahora, actor):
        try:
            modelo = self._pendiente(token_hash)

            if modelo.proposito != "alta_usuario":
                raise ValueError("Este código no corresponde a un alta administrativa.")
            
            self._actor(modelo, actor)
            valor = self._verificar(modelo, codigo_hash, ahora)
            usuario = UsuarioModel(**valor.datos, estado="activo")

            self.db.add(usuario)
            self.db.flush()
            # Se conserva la sesión del administrador; nunca se entra como el nuevo usuario.
            modelo.consumido_en, modelo.datos, modelo.codigo_hash = ahora, {}, ""
            self.db.commit()
            return {"registro": usuario.registro, "rol": usuario.rol, "nombre": usuario.nombre}
        except Exception:
            self.db.rollback()
            raise

    def verificar_recuperacion(self, token_hash, codigo_hash, recuperacion_hash, ahora):
        try:
            modelo = self._pendiente(token_hash)

            if modelo.proposito != "recuperar_password":
                raise ValueError("Este código no corresponde a una recuperación.")
            
            self._verificar(modelo, codigo_hash, ahora)
            usuario = self.db.get(UsuarioModel, modelo.registro)
            self._comprobar_password_ref(modelo, usuario)
            modelo.verificado_en = ahora
            modelo.codigo_hash = ""
            modelo.recuperacion_hash = recuperacion_hash
            modelo.recuperacion_expira_en = ahora + timedelta(minutes=10)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    def _comprobar_password_ref(self, pendiente, usuario):
        if not usuario or usuario.estado != "activo" or not compare_digest(
            pendiente.datos.get("password_ref", ""), sha256(usuario.password_hash.encode()).hexdigest(),
        ):
            raise ValueError("La solicitud ya no está vigente. Solicita un código nuevo.")

    def obtener_recuperacion(self, recuperacion_hash, ahora):
        pendiente = self.db.query(Modelo).filter_by(recuperacion_hash=recuperacion_hash).one_or_none()
        
        if not pendiente or not pendiente.verificado_en or pendiente.consumido_en or ahora >= pendiente.recuperacion_expira_en:
            raise ValueError("La autorización de recuperación venció o ya fue utilizada. Solicita otro código.")
        
        self._comprobar_password_ref(pendiente, self.db.get(UsuarioModel, pendiente.registro))
        return entidad(pendiente)

    # Bloquear usuario antes de las solicitudes mantiene el mismo orden en ambos cambios de contraseña.
    def restablecer(self, recuperacion_hash, password_hash, token_sesion_hash, ahora):
        try:
            pendiente = self.obtener_recuperacion(recuperacion_hash, ahora)
            usuario = self.db.query(UsuarioModel).filter_by(registro=pendiente.registro).populate_existing().with_for_update().one()
            modelo = self.db.query(Modelo).filter_by(recuperacion_hash=recuperacion_hash).populate_existing().with_for_update().one_or_none()
            
            if not modelo or modelo.consumido_en or ahora >= modelo.recuperacion_expira_en:
                raise ValueError("La autorización de recuperación ya no está disponible.")
            
            self._comprobar_password_ref(modelo, usuario)
            usuario.password_hash = password_hash #se asigna la nueva contraseña
            
            self.db.query(SesionUsuarioModel).filter_by(usuario_registro=usuario.registro, revocado_en=None).update({"revocado_en": ahora})
            tipo = "cliente" if usuario.rol == "cliente" else "personal"
            expira = ahora + (timedelta(days=30) if tipo == "cliente" else timedelta(hours=8))

            #se crea nueva sesión para el usuario con la nueva contraseña
            self.db.add(SesionUsuarioModel(
                usuario_registro=usuario.registro, token_hash=token_sesion_hash, tipo_sesion=tipo,
                creado_en=ahora, ultima_actividad_en=ahora, expira_en=expira,
            ))
            self._invalidar_recuperaciones(usuario.registro, ahora)
            self.db.flush()
            
            resultado = {"usuario_registro": usuario.registro, "rol": usuario.rol, "nombre": usuario.nombre,
                        "apellidos": usuario.apellidos, "correo": usuario.correo, "tipo_sesion": tipo, "expira_en": expira}
            self.db.commit()
            return resultado
        except Exception:
            self.db.rollback()
            raise

        #actualiza la tabla de registros pendientes para que no se pueda usar el mismo código de recuperación nuevamente
    def _invalidar_recuperaciones(self, registro, ahora):
        self.db.query(Modelo).filter_by(registro=registro, proposito="recuperar_password").update({
            "consumido_en": ahora, "datos": {}, "codigo_hash": "", "recuperacion_hash": None,
        }, synchronize_session=False)

    def cambiar_password(self, registro, hash_anterior, hash_nuevo, sesion_hash, ahora):
        try:
            usuario = self.db.query(UsuarioModel).filter_by(registro=registro).populate_existing().with_for_update().one_or_none()
            if not usuario or usuario.estado != "activo" or not compare_digest(usuario.password_hash, hash_anterior):
                raise ValueError("La contraseña cambió durante la operación. Vuelve a intentarlo.")
            sesion = self.db.query(SesionUsuarioModel).filter_by(token_hash=sesion_hash, usuario_registro=registro).populate_existing().with_for_update().one_or_none()
            if not sesion or sesion.revocado_en or ahora >= sesion.expira_en:
                raise PermissionError("La sesión ya no está vigente. Inicia sesión nuevamente.")
            usuario.password_hash = hash_nuevo
            self.db.query(SesionUsuarioModel).filter(
                SesionUsuarioModel.usuario_registro == registro, SesionUsuarioModel.token_hash != sesion_hash,
                SesionUsuarioModel.revocado_en.is_(None),
            ).update({"revocado_en": ahora})
            self._invalidar_recuperaciones(registro, ahora)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    # Un reintento genera un código nuevo: el original solo existe como hash.
    def para_notificacion(self, notificacion_id, actor):
        notificacion = self.db.get(NotificacionModel, notificacion_id)
        if not notificacion:
            raise LookupError("Notificación no encontrada.")
        if actor.rol == "cliente" and notificacion.usuario_registro != actor.registro:
            raise PermissionError("No puedes consultar esta notificación.")
        partes = notificacion.clave_evento.split(":")
        if len(partes) != 3 or partes[0] != "registro-email":
            raise ValueError("Esta notificación no dispone de un envío de código reintentable.")
        modelo = self.db.get(Modelo, partes[1])
        if not modelo:
            raise ValueError("La solicitud relacionada ya no existe.")
        self._actor(modelo, actor)
        return entidad(modelo)

    def preparar_reintento(self, notificacion_id, token_hash, codigo_hash, ahora, actor):
        try:
            pendiente = self.para_notificacion(notificacion_id, actor)
            modelo = self._pendiente(pendiente.token_hash)
            notificacion = self.db.query(NotificacionModel).filter_by(id=notificacion_id).populate_existing().with_for_update().one()
            if notificacion.estado != "fallido" or notificacion.intentos >= 5 or modelo.token_hash != token_hash:
                raise ValueError("La notificación no permite este reintento.")
            self._actor(modelo, actor)
            valor = entidad(modelo)
            if valor.verificado_en:
                raise ValueError("El código ya fue validado; no es necesario reenviarlo.")
            valor.renovar(ahora)
            valor.codigo_hash = codigo_hash
            aplicar(modelo, valor)
            notificacion.estado = "pendiente"
            notificacion.clave_evento = f"registro-email:{modelo.id}:{uuid4()}"
            clave = notificacion.clave_evento
            self.db.commit()
            return valor, clave
        except Exception:
            self.db.rollback()
            raise
