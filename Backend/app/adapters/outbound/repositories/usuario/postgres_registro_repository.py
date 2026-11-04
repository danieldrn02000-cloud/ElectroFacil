from dataclasses import fields
from uuid import uuid4

from sqlalchemy import or_

from app.domain.entities.usuario.registro_pendiente import RegistroPendiente
from app.domain.ports.usuario.registro_repository import RegistroRepository
from app.infrastructure.database.models.usuario.registro_pendiente_model import RegistroPendienteModel as Modelo
from app.infrastructure.database.models.usuario.usuario import UsuarioModel
from app.infrastructure.database.models.usuario.sesiones_usuarios_model import SesionUsuarioModel
from app.infrastructure.database.models.miscelaneos.notificaciones_model import NotificacionModel


# Conversión explícita para que las reglas del dominio no dependan de SQLAlchemy.
def entidad(modelo):
    return RegistroPendiente(**{f.name: getattr(modelo, f.name) for f in fields(RegistroPendiente)})

#aplicar los cambios de la entidad al modelo para persistir en la base de datos
def aplicar(modelo, valor):
    for campo in fields(RegistroPendiente):
        setattr(modelo, campo.name, getattr(valor, campo.name))


# La confirmación crea usuario y sesión y consume el código una sola vez.
class PostgresRegistroRepository(RegistroRepository):
    def __init__(self, db):
        self.db = db

    def obtener(self, token_hash):
        modelo = self.db.query(Modelo).filter_by(token_hash=token_hash).one_or_none()
        if modelo is None:
            raise ValueError("No hay un registro pendiente. Completa el formulario de registro.")
        return entidad(modelo)

    def preparar(self, datos, token_hash, codigo_hash, ahora, token_anterior=None, proposito="registro", actor_registro=None, destinatario=None):
        try:
            existente = self.db.query(UsuarioModel).filter(or_(
                UsuarioModel.registro == datos["registro"], UsuarioModel.correo == datos["correo"],
            )).first()
            if existente and proposito != "recuperar_password":
                raise ValueError("Ya existe una cuenta con ese registro o correo. Inicia sesión.")
            
            consulta = self.db.query(Modelo).filter_by(proposito=proposito)
            if token_anterior:
                consulta = consulta.filter_by(token_hash=token_anterior)
            else:
                consulta = consulta.filter_by(registro=datos["registro"])
                #la linea de abajo sirve para que no se pueda crear un nuevo registro si ya hay uno pendiente de confirmación
            modelo = consulta.populate_existing().with_for_update().one_or_none()

            if token_anterior and modelo is None:
                raise ValueError("El registro pendiente no existe.")
            
            #valor es la entidad que representa el registro pendiente, si no existe se crea uno nuevo
            valor = entidad(modelo) if modelo else RegistroPendiente(
                str(uuid4()), datos["registro"], datos["correo"], datos, token_hash,
                codigo_hash, ahora, ahora, ahora,
            )

            # Una recuperación nueva invalida la autorización anterior, conservando sus límites.
            if proposito == "recuperar_password" and not token_anterior:
                valor.consumido_en = valor.verificado_en = None
                valor.recuperacion_hash = valor.recuperacion_expira_en = None

            valor.renovar(ahora)
            valor.datos = datos
            valor.correo = datos["correo"] if destinatario is None else destinatario
            valor.proposito, valor.actor_registro = proposito, actor_registro
            valor.token_hash, valor.codigo_hash = token_hash, codigo_hash
            if modelo is None:
                modelo = Modelo()
                self.db.add(modelo)

            aplicar(modelo, valor)
            clave = f"registro-email:{valor.id}:{uuid4()}"

            # Un registro desconocido sigue la misma respuesta pública, sin destinatario ficticio.
            if not valor.correo:
                self.db.flush() #flush sirve para que se genere el id del modelo antes de hacer commit
                self.db.commit()
                return valor, None, clave
            
            notificacion = NotificacionModel(
                usuario_registro=actor_registro if proposito == "alta_usuario" else datos["registro"] if proposito == "recuperar_password" else None,
                tipo={"registro": "verificacion_registro", "alta_usuario": "alta_usuario", "recuperar_password": "recuperacion_password"}[proposito], destinatario=valor.correo,
                clave_evento=clave, estado="pendiente", intentos=0,
            )

            self.db.add(notificacion)
            self.db.flush()
            resultado = (valor, notificacion.id, clave)
            self.db.commit()
            return resultado
        except Exception:
            self.db.rollback()
            raise

    # Auditoría de cada envío; nunca guardar el código ni errores sensibles del SDK.
    def estado_correo(self, registro_id):
        notificacion = self.db.query(NotificacionModel).filter(
            NotificacionModel.clave_evento.like(f"registro-email:{registro_id}:%"),
        ).order_by(NotificacionModel.id.desc()).first()
        return notificacion.estado if notificacion else "fallido"

    def resultado_correo(self, notificacion_id, enviado, ahora):
        try:
            notificacion = self.db.get(NotificacionModel, notificacion_id)
            notificacion.estado = "enviado" if enviado else "fallido"
            notificacion.intentos += 1
            notificacion.ultimo_intento_en = ahora
            notificacion.enviado_en = ahora if enviado else None
            notificacion.error = None if enviado else "El proveedor no pudo aceptar el correo de verificación."
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    # El bloqueo de fila serializa confirmaciones y reenvíos de una misma solicitud.
    def confirmar(self, token_hash, codigo_hash, ahora, sesion):
        try:
            modelo = self.db.query(Modelo).filter_by(token_hash=token_hash).populate_existing().with_for_update().one_or_none()
            if modelo is None:
                raise ValueError("No hay un registro pendiente. Completa el formulario de registro.")
            valor = entidad(modelo)
            if valor.proposito != "registro":
                raise ValueError("Este código corresponde a otra operación.")
            
            try:
                valor.verificar(codigo_hash, ahora)
            except ValueError:
                aplicar(modelo, valor)
                self.db.commit()  # Persistir intentos inválidos también ante solicitudes simultáneas.
                raise

            #crear usuario y sesión en la misma transacción para evitar inconsistencias
            usuario = UsuarioModel(**valor.datos, rol="cliente", estado="activo")
            self.db.add(usuario)
            self.db.flush()

            sesion.usuario_registro = usuario.registro
            guardada = SesionUsuarioModel(**{k: v for k, v in vars(sesion).items() if k != "id"})
            self.db.add(guardada)

            # Consumir el código y limpiar datos sensibles para que no se pueda reutilizar ni exponer.
            #actualizar el modelo con los cambios del valor y limpiar datos sensibles
            valor.consumido_en, valor.datos, valor.codigo_hash = ahora, {}, ""
            aplicar(modelo, valor)
            self.db.query(NotificacionModel).filter(
                NotificacionModel.clave_evento.like(f"registro-email:{valor.id}:%"),
            ).update({"usuario_registro": usuario.registro}, synchronize_session=False)
            self.db.flush()
            
            resultado = {
                "usuario_registro": usuario.registro, "rol": "cliente", "nombre": usuario.nombre,
                "apellidos": usuario.apellidos, "correo": usuario.correo,
                "tipo_sesion": "cliente", "expira_en": sesion.expira_en,
            }
            self.db.commit()
            return resultado
        
        except Exception:
            self.db.rollback()
            raise
