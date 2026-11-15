from datetime import datetime, timezone

from app.infrastructure.database import models as m
from app.domain.ports.pago.reembolso_personal_repository import ReembolsoPersonalRepository
from app.domain.policies.correo_reembolso import contenido_correo_reembolso
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo
from app.adapters.outbound.repositories.catalogo.postgres_carrito_actual_repository import PostgresCarritoActualRepository
from app.adapters.outbound.eventos.reembolsos import notificar_reembolsos


class PostgresReembolsoPersonalRepository(ReembolsoPersonalRepository):
    def __init__(self, db):
        self.db = db

    def _personal(self, actor):
        #se busca al personal y se corroboran permisos
        usuario = PostgresCarritoActualRepository(self.db)._usuario(actor)
        autorizar_gestion_catalogo(usuario.rol)
        return usuario

    def _publico(self, r):
        #formato de devolución al frontend
        return {'id': r.id, 'estado_solicitud': r.estado_solicitud,
                'metodo_devolucion': r.metodo_devolucion, 'reembolsado_en': r.reembolsado_en}

    def decidir(self, actor, solicitud_id, decision, motivo, efectivo_entregado):
        try:
            #se  busca al personal y la solicitud de reembolso
            self._personal(actor)
            r = self.db.get(m.ReembolsoModel, solicitud_id)
            if not r:
                raise LookupError('Solicitud no encontrada.')
            
            # Se busca el pedido y se bloquea el registro
            pedido = (self.db.query(m.OrdenPedidoModel).filter_by(id=r.pedido_id)
                      .populate_existing().with_for_update().one_or_none())
            if not pedido:
                raise ValueError('La solicitud histórica requiere revisar su pedido antes de decidir.')

            #se obtiene la solicitud y se corrobora que no haya sido procesada antes
            r = self.db.query(m.ReembolsoModel).filter_by(id=solicitud_id).populate_existing().with_for_update().one()
            if r.estado_solicitud == decision:
                if r.observacion_revision != (motivo or None):
                    raise ValueError('La solicitud ya fue revisada con otros datos.')
                
                resultado = self._publico(r)
                self.db.commit()
                return resultado
            
            if r.estado_solicitud != 'pendiente':
                raise ValueError('Solo se pueden revisar solicitudes pendientes.')
            
            if not pedido.entregado_en or pedido.cancelado_en or pedido.estado_pago != 'finalizado':
                raise ValueError('El pedido debe estar entregado y pagado para revisar esta solicitud.')
            
            if r.metodo_devolucion not in {'efectivo', 'en_linea'}:
                raise ValueError('Revisa el método de devolución de la solicitud histórica.')
            
            if decision == 'aprobado':
                if r.metodo_devolucion == 'efectivo' and not efectivo_entregado:
                    raise ValueError('Confirma que entregaste el importe en efectivo al cliente.')
                
                if r.metodo_devolucion == 'en_linea' and efectivo_entregado:
                    raise ValueError('El pago en línea no se puede devolver en efectivo desde este flujo.')
            
            ahora = datetime.now(timezone.utc)

            #se actualizan campos de la solicitud
            r.estado_solicitud = decision
            r.revisado_por_id = actor.registro
            r.revisado_en = ahora
            r.observacion_revision = motivo or None
            
            if decision == 'aprobado' and r.metodo_devolucion == 'efectivo':
                r.reembolsado_en = ahora
            
            # Decisión y correo se confirman juntos. El SDK se ejecuta fuera de esta petición.
            usuario = self.db.get(m.UsuarioModel, pedido.registro_usuario)
            asunto, texto = contenido_correo_reembolso(r)

            #se añade un nuevo registro a la BD y despuepes se crea notificacion de reembolso
            self.db.add(m.NotificacionModel(
                usuario_registro=usuario.registro, destinatario=usuario.correo,
                tipo='reembolso_decision', clave_evento=f'reembolso-decision:{r.id}',
                contexto={'reembolso': r.id, 'asunto': asunto, 'texto': texto},
                estado='pendiente', intentos=0))
            
            notificar_reembolsos(self.db)
            resultado = self._publico(r)
            self.db.commit()
            return resultado
        except Exception:
            self.db.rollback()
            raise

    def agregar_categoria(self, actor, categoria_id):
        try:
            #se obtienen usuario y categoria activa
            self._personal(actor)
            categoria = self.db.query(m.CategoriaModel).filter_by(id=categoria_id).populate_existing().with_for_update().one_or_none()
            
            if not categoria or not categoria.activa:
                raise ValueError('Selecciona una categoría activa del catálogo.')

            #se busca exclusión y si no hay se crea una 
            exclusion = self.db.query(m.CategoriaSinGarantiaModel).filter_by(categoria_id=categoria.id).one_or_none()
            if not exclusion:
                exclusion = m.CategoriaSinGarantiaModel(nombre=categoria.nombre, categoria_id=categoria.id)
                self.db.add(exclusion)
                self.db.flush()
                notificar_reembolsos(self.db)

            resultado = {'id': exclusion.id, 'nombre': exclusion.nombre, 'categoria_id': exclusion.categoria_id}
            self.db.commit()
            return resultado
        except Exception:
            self.db.rollback()
            raise

    def eliminar_categoria(self, actor, exclusion_id):
        try:
            self._personal(actor)
            exclusion = self.db.get(m.CategoriaSinGarantiaModel, exclusion_id)
            
            if exclusion:
                self.db.query(m.CategoriaModel).filter_by(id=exclusion.categoria_id).with_for_update().one()
            
                exclusion = self.db.query(m.CategoriaSinGarantiaModel).filter_by(id=exclusion_id).populate_existing().one_or_none()
                if exclusion:
                    self.db.delete(exclusion)
                    notificar_reembolsos(self.db)
            
            self.db.commit()
            return {'id': exclusion_id, 'eliminado': True}
        except Exception:
            self.db.rollback()
            raise
