from datetime import datetime, timezone

from sqlalchemy import func

from app.domain.ports.pago.reembolso_cliente_repository import ReembolsoClienteRepository
from app.infrastructure.database import models as m
from app.adapters.outbound.repositories.catalogo.postgres_carrito_actual_repository import PostgresCarritoActualRepository
from app.adapters.outbound.eventos.reembolsos import registrar_aviso_reembolso, notificar_reembolsos


class PostgresReembolsoClienteRepository(ReembolsoClienteRepository):
    def __init__(self, db):
        self.db = db

    # Usuario → pedido → solicitud: el pedido serializa operaciones concurrentes.
    def _usuario(self, actor):
        #obtención y validación de usuario
        usuario = PostgresCarritoActualRepository(self.db)._usuario(actor)
        if usuario.rol != 'cliente':
            raise PermissionError('Se requiere una cuenta de cliente.')

    #obtención y validación de pedido, with for update bloquea filas y se consigue maximo uno o niguno
    def _pedido(self, actor, pedido_id):
        #obtención de pedido, se filtra por id  y registro, y se bloquean
        pedido = (
            self.db.query(m.OrdenPedidoModel)
            .filter_by(id=pedido_id, registro_usuario=actor.registro)
            .populate_existing().with_for_update().one_or_none()
        )
        if not pedido:
            raise LookupError('Pedido no encontrado.')
        return pedido

    #formato de respuesta 
    def _publico(self, solicitud):
        return {
            'id': solicitud.id, 'pedido_id': solicitud.pedido_id,
            'estado_solicitud': solicitud.estado_solicitud,
            'importe': str(solicitud.importe),
        }

    #solictar reembolso
    def solicitar(self, actor, pedido_id, detalle_id, motivo, clave):
        try:
            #obtiene usuario y pedido
            self._usuario(actor)
            pedido = self._pedido(actor, pedido_id)

            #Obtiene reembolso anterior
            anterior = self.db.query(m.ReembolsoModel).filter_by(clave_idempotencia=clave).one_or_none()
            if anterior:
                if (anterior.pedido_id != pedido.id or
                        anterior.detalle_pedido_id != detalle_id or anterior.motivo != motivo):
                    raise ValueError('La solicitud ya se utilizó con otros datos.')
                return self._publico(anterior)

            if (not pedido.entregado_en or pedido.cancelado_en or
                    pedido.estado_pedido not in {'finalizado', 'mostrador'} or
                    pedido.estado_pago != 'finalizado'):
                raise ValueError('Solo puedes solicitar reembolso de un pedido entregado y pagado.')

            #busca el producto a reembolsar y se comprueba que el pedido pertenezca al pedido
            detalle = self.db.query(m.DetallePedidoModel).filter_by(
                id=detalle_id, orden_pedido_id=pedido.id, activo=True,
            ).one_or_none()

            if not detalle:
                raise LookupError('El producto no pertenece a este pedido.')

            #obtiene producto
            producto = self.db.get(m.ProductoModel, detalle.producto_id)
            if not producto:
                raise LookupError('Producto no encontrado.')

            # Se obtiene la categoria del producto
            # La configuración usa este mismo bloqueo para serializar altas/bajas de exclusiones.
            self.db.query(m.CategoriaModel).filter_by(id=producto.categoria_id).with_for_update().one()

            #Se comprueba que la categoria no pertenezca al listado de exclusión
            if self.db.query(m.CategoriaSinGarantiaModel).filter_by(categoria_id=producto.categoria_id).first():
                raise ValueError('La categoría de este producto no tiene garantía.')

            #comprueba reembolso
            if (self.db.query(m.ReembolsoModel).filter_by(detalle_pedido_id=detalle.id)
                    .filter(m.ReembolsoModel.estado_solicitud.in_(['pendiente', 'aprobado'])).first()):
                raise ValueError('Este producto ya tiene una solicitud pendiente o aprobada.')

            # El pago original determina el medio futuro; aquí no se devuelve dinero.
            pago = None
            if pedido.metodo_pago == 'virtual':
                pago = self.db.query(m.PagoVirtualModel).filter_by(pedido_id=pedido.id, status='approved').one_or_none()
                if not pago:
                    raise ValueError('El pago en línea requiere revisión del personal.')
            
            importe = detalle.precio_unitario * detalle.cantidad
            #se calcula el importe comprometido a reembolsar
            comprometido = (
                self.db.query(func.coalesce(func.sum(m.ReembolsoModel.importe), 0))
                .filter_by(pedido_id=pedido.id)
                .filter(m.ReembolsoModel.estado_solicitud.in_(['pendiente', 'aprobado'])).scalar()
            )

            #compraciones de importe
            if importe > pedido.total - comprometido:
                raise ValueError('El importe supera el saldo disponible para solicitudes de este pedido.')
            if importe <= 0:
                raise ValueError('Este producto no tiene un importe reembolsable.')

            #se configuran pago_id, detalle_pedido_id, estado_solicitud y metodo de devolucion
            solicitud = m.ReembolsoModel(
                pago_id=pago.id if pago else None, pedido_id=pedido.id,
                detalle_pedido_id=detalle.id, importe=importe, motivo=motivo,
                estado_solicitud='pendiente', clave_idempotencia=clave,
                metodo_devolucion='en_linea' if pago else 'efectivo',
            )

            #se añada a la lista de tareas, se ejecuta de manera no permanente y se registra un aviso de reembolso
            self.db.add(solicitud)
            self.db.flush()
            registrar_aviso_reembolso(self.db, solicitud)

            resultado = self._publico(solicitud)
            self.db.commit()
            return resultado
        except Exception:
            self.db.rollback()
            raise

    def cancelar(self, actor, solicitud_id):
        try:
            #se busca usuario y solicitud
            self._usuario(actor)
            solicitud = (
                self.db.query(m.ReembolsoModel)
                .join(m.OrdenPedidoModel, m.ReembolsoModel.pedido_id == m.OrdenPedidoModel.id)
                .filter(m.ReembolsoModel.id == solicitud_id, m.OrdenPedidoModel.registro_usuario == actor.registro)
                .one_or_none()
            )
            
            if not solicitud:
                raise LookupError('Solicitud no encontrada.')
            self._pedido(actor, solicitud.pedido_id)

            #se busca solicitud y se bloquea el registro de reembolso
            solicitud = (self.db.query(m.ReembolsoModel).filter_by(id=solicitud_id)
                         .populate_existing().with_for_update().one())
            
            if solicitud.estado_solicitud == 'cancelado':
                return self._publico(solicitud)
           
            if solicitud.estado_solicitud != 'pendiente':
                raise ValueError('Solo puedes cancelar solicitudes pendientes.')

            solicitud.estado_solicitud = 'cancelado'
            solicitud.cancelado_en = datetime.now(timezone.utc)
            notificar_reembolsos(self.db)
           
            resultado = self._publico(solicitud)
            self.db.commit()
            return resultado
        except Exception:
            self.db.rollback()
            raise
