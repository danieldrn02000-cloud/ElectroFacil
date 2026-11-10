from uuid import uuid4
from sqlalchemy import text

from app.domain.ports.usuario.moderacion_repository import ModeracionRepository
from app.domain.policies.moderacion_usuario import nuevo_estado
from app.domain.policies.estado_usuario import fecha_actual_mexico
from app.infrastructure.database.models.usuario.usuario import UsuarioModel
from app.infrastructure.database.models.usuario.sesiones_usuarios_model import SesionUsuarioModel
from app.infrastructure.database.models.usuario.registro_pendiente_model import RegistroPendienteModel
from app.infrastructure.database.models.miscelaneos.notificaciones_model import NotificacionModel

TIPOS_AVISO = {"suspension_usuario", "baja_usuario"}


# El estado y todas las revocaciones se confirman juntos, antes de intentar el correo externo.
class PostgresModeracionRepository(ModeracionRepository):
    def __init__(self, db):
        self.db = db

    def _usuarios_bloqueados(self, registro, actor):
        filas = self.db.query(UsuarioModel).filter(UsuarioModel.registro.in_({registro, actor.registro})).order_by(UsuarioModel.registro).populate_existing().with_for_update().all()
        usuarios = {u.registro: u for u in filas}
        administrador = usuarios.get(actor.registro)
        
        if not administrador or administrador.estado != "activo" or administrador.rol != "administrador":
            raise PermissionError("Solo un administrador con sesión activa puede gestionar usuarios.")
        
        if registro not in usuarios:
            raise LookupError("Usuario no encontrado.")
        return usuarios[registro], administrador

    def aplicar(self, registro, accion, motivo, dias, actor, ahora):
        try:
            usuario, administrador = self._usuarios_bloqueados(registro, actor)
            estado, hasta = nuevo_estado(usuario, accion, dias, fecha_actual_mexico(ahora))
            usuario.estado, usuario.suspendido_hasta = estado, hasta

            # Revocar también al reactivar evita que una cookie anterior vuelva a ser válida.
            revocadas = self.db.query(SesionUsuarioModel).filter_by(usuario_registro=registro, revocado_en=None).update({"revocado_en": ahora}, synchronize_session=False)
           
            if accion in {"suspender", "baja", "reactivar"}:
                self.db.query(RegistroPendienteModel).filter_by(registro=registro, proposito="recuperar_password").update({
                    "consumido_en": ahora, "datos": {}, "codigo_hash": "", "recuperacion_hash": None,
                }, synchronize_session=False)
            
            aviso = None
            if accion in {"suspender", "baja"}:
                contexto = {"accion": accion, "motivo": motivo.strip(), "dias": dias,
                            "correo_admin": administrador.correo, "admin_registro": administrador.registro,
                            "suspendido_hasta": hasta.isoformat() if hasta else None}
                
                notificacion = NotificacionModel(
                    usuario_registro=registro, tipo="suspension_usuario" if accion == "suspender" else "baja_usuario",
                    destinatario=usuario.correo, clave_evento=f"moderacion-email:{uuid4()}",
                    estado="pendiente", intentos=0, contexto=contexto,
                )
                self.db.add(notificacion)
                self.db.flush()
                aviso = {"id": notificacion.id, "destinatario": notificacion.destinatario,
                            "contexto": contexto, "clave": notificacion.clave_evento}
            
            if accion == "reactivar":
                # Conservar el historial, pero impedir reenviar un aviso cuya sanción fue anulada.
                anteriores = self.db.query(NotificacionModel).filter(
                    NotificacionModel.usuario_registro == registro, NotificacionModel.tipo.in_(TIPOS_AVISO),
                    NotificacionModel.estado.in_(["pendiente", "fallido"]),
                ).with_for_update().all()

                for n in anteriores:
                    n.contexto = {**(n.contexto or {}), "anulada": True}

            self.db.flush()
            resultado = {"registro": registro, "estado": estado, "suspendido_hasta": hasta, "sesiones_revocadas": revocadas}
            self.db.commit()
            return resultado, aviso
        
        except Exception:
            self.db.rollback()
            raise

    # Cambio de permisos y revocación se confirman juntos; no se envía correo por esta acción.
    def cambiar_rol(self, registro, rol, actor, ahora):
        try:
            # Serializar cambios de rol impide que dos administradores eliminen el último acceso a la vez.
            self.db.execute(text('SELECT pg_advisory_xact_lock(-994813)'))
            
            usuario, _ = self._usuarios_bloqueados(registro, actor)
            cambiado = usuario.rol != rol
            # se verifica que no se eliminen a todos los admins
            if cambiado and usuario.rol == 'administrador' and usuario.estado == 'activo' and rol != 'administrador':
                administradores = self.db.query(UsuarioModel).filter_by(rol='administrador', estado='activo').count()
                if administradores <= 1: raise ValueError('Debe permanecer al menos un administrador activo.')
            revocadas = 0

            #se cambia el rol y se revoca la sesion
            if cambiado:
                usuario.rol = rol
                revocadas = self.db.query(SesionUsuarioModel).filter_by(usuario_registro=registro, revocado_en=None).update({'revocado_en': ahora}, synchronize_session=False)
                self.db.query(RegistroPendienteModel).filter_by(actor_registro=registro, proposito='alta_usuario', consumido_en=None).update(
                    {'consumido_en': ahora, 'datos': {}, 'codigo_hash': ''}, synchronize_session=False)
            
            self.db.commit()
            return {'registro': registro, 'rol': rol, 'cambiado': cambiado, 'propio': actor.registro == registro, 'sesiones_revocadas': revocadas}
        except Exception:
            self.db.rollback(); raise

    # Aceptado por el proveedor no equivale a entrega confirmada al buzón.
    def resultado_envio(self, notificacion_id, enviado, ahora):
        try:
            n = self.db.query(NotificacionModel).filter_by(id=notificacion_id).populate_existing().with_for_update().one()
            n.intentos += 1
            n.ultimo_intento_en = ahora
            n.estado = "enviado" if enviado else "fallido"
            n.enviado_en = ahora if enviado else None
            n.error = None if enviado else "El proveedor no pudo aceptar el aviso administrativo."
            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

    def tipo_notificacion(self, notificacion_id):
        n = self.db.get(NotificacionModel, notificacion_id)
        if not n:
            raise LookupError("Notificación no encontrada.")
        return n.tipo

    def preparar_reintento(self, notificacion_id, actor, ahora):
        try:
            inicial = self.db.get(NotificacionModel, notificacion_id)

            if not inicial or inicial.tipo not in TIPOS_AVISO:
                raise LookupError("Aviso administrativo no encontrado.")
            
            usuario, administrador = self._usuarios_bloqueados(inicial.usuario_registro, actor)
            n = self.db.query(NotificacionModel).filter_by(id=notificacion_id).populate_existing().with_for_update().one()
            contexto = n.contexto or {}
            esperado = "suspendido" if n.tipo == "suspension_usuario" else "baja"
            
            if n.estado != "fallido" or n.intentos >= 5:
                raise ValueError("El aviso no permite reintento.")
            
            if contexto.get("anulada") or usuario.estado != esperado or (usuario.suspendido_hasta.isoformat() if usuario.suspendido_hasta else None) != contexto.get("suspendido_hasta"):
                raise ValueError("La restricción fue anulada o cambió; este aviso ya no se puede reenviar.")
            if usuario.suspendido_hasta and fecha_actual_mexico(ahora) >= usuario.suspendido_hasta:
                raise ValueError("La suspensión ya venció; no se puede reenviar ese aviso.")
            
            n.estado = "pendiente"
            clave = n.clave_evento
            
            self.db.commit()
            return {"id": n.id, "destinatario": n.destinatario, "contexto": contexto, "clave": clave}
        except Exception:
            self.db.rollback()
            raise
