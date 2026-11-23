from sqlalchemy import and_, or_
from app.domain.ports.pedido.vencimiento_pedido_repository import VencimientoPedidoRepository
from app.domain.policies.vencimiento_pedido import estado_por_vencimiento, siguiente_vencimiento
from app.domain.policies.franja_revision import proxima_revision
from app.domain.policies.elegibilidad_reembolso import MOTIVO_VENCIMIENTO
from app.adapters.outbound.eventos.postgres_notificaciones import notificar_pedidos, registrar_aviso_pedido
from app.adapters.outbound.repositories.pedido.liberar_reserva_pedido import liberar_reserva
from app.infrastructure.database import models as m

# Aqui se aplican los cambios de vencimiento sobre la base de datos
class PostgresVencimientoPedidoRepository(VencimientoPedidoRepository):
    def __init__(self, db): self.db = db

    #selecciona candidatos
    def procesar(self, ahora):
        #busca pedidos:
        filtro = and_(m.OrdenPedidoModel.estado_pedido.in_(['pendiente','listo','prorroga']), #filtra por estado
            or_(m.OrdenPedidoModel.proximo_vencimiento_en.is_(None), m.OrdenPedidoModel.proximo_vencimiento_en <= ahora),
            m.OrdenPedidoModel.fecha_programada.is_not(None), m.OrdenPedidoModel.entregado_en.is_(None),#con fecha programada
            m.OrdenPedidoModel.cancelado_en.is_(None), or_(m.OrdenPedidoModel.limite_prorroga <= ahora,#sin entrega ni cancelación
                and_(m.OrdenPedidoModel.estado_pedido != 'prorroga', m.OrdenPedidoModel.limite_retiro <= ahora))) #cuyo limite de prorroga ya venció

        #despues bloqueo coordina procesos concurrentes. skip_locked=true permite omitir filas que otro proceso ya está atendiendo
        ids = [fila[0] for fila in self.db.query(m.OrdenPedidoModel.id).filter(filtro).order_by(m.OrdenPedidoModel.id).with_for_update(skip_locked=True).limit(100).all()]
        resultado = {'actualizados': 0, 'errores': [], 'consultados': len(ids)}
        
        for id in ids:
            #despues vuelve a consultar y bloquear cada pedido antes de decidir que hacer
            # esto importa porque su estado pudo cambiar desde la selección inicial
            try:
                pedido = self.db.query(m.OrdenPedidoModel).filter_by(id=id).populate_existing().with_for_update(skip_locked=True).one_or_none()
                #la decision se delega, en lugar de 
                destino = estado_por_vencimiento(pedido, ahora) if pedido else None
        
                if not destino:
                    self.db.rollback(); continue

                #si el pedido esta cancelado entonces cancela y escribe motivo
                if destino == 'cancelado':
                    self._liberar(pedido, ahora)
                    pedido.cancelado_en = ahora
                    pedido.motivo_cancelacion = MOTIVO_VENCIMIENTO
                    pedido.token_recoleccion_hash = pedido.codigo_recoleccion_hash = pedido.recoleccion_cifrada = None
                    pedido.intentos_recoleccion = 0; pedido.recoleccion_bloqueada_hasta = None

                    #estado_pago y estado _pedido se cambian
                    if pedido.estado_pago == 'finalizado': pedido.estado_pago = 'reembolso pendiente'
                
                pedido.estado_pedido = destino
                pedido.proximo_vencimiento_en = siguiente_vencimiento(pedido)
                #se añade registro de historial
                self.db.add(m.HistorialPedidoModel(orden_pedido_id=pedido.id, usuario_id=None,
                    tipo_evento=f'{destino}_por_vencimiento', clave_evento=f'vencimiento:{pedido.id}:{destino}', creado_en=ahora, activo=True))
                
                self.db.flush()
                if destino == 'cancelado': registrar_aviso_pedido(self.db, pedido, 'cancelado')
                else: notificar_pedidos(self.db, registro=pedido.registro_usuario)
                self.db.commit()
                resultado['actualizados'] += 1
        
            except Exception:
                self.db.rollback()
                resultado['errores'].append(id)
                # Una inconsistencia no debe provocar un ciclo continuo sobre la misma fila.
                pendiente = self.db.query(m.OrdenPedidoModel).filter_by(id=id).with_for_update(skip_locked=True).one_or_none()
                if pendiente:
                    pendiente.proximo_vencimiento_en = proxima_revision(ahora)
                    self.db.commit()
        return resultado

    def _liberar(self, pedido, ahora):
        liberar_reserva(self.db, pedido, ahora)
