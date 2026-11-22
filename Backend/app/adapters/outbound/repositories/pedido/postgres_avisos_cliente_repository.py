from sqlalchemy import func, update, and_, or_
from app.domain.ports.pedido.avisos_pedido_repository import AvisosPedidoRepository
from app.infrastructure.database import models as m

# Las cancelaciones permanecen pendientes hasta que su propietario las reconoce.
class PostgresAvisosClienteRepository(AvisosPedidoRepository):
    def __init__(self, db): self.db = db

    #hace dos consultas
    def estado(self, registro):
        #obtiene el ultimo identificador de aviso perteneciente a la cuenta del registro
        ultimo = self.db.query(func.max(m.AvisoPedidoListoModel.id)).filter_by(registro_usuario=registro).scalar() or 0
        #luego busca si existe al menos un aviso que cumpla estas condiciones
        nuevos = self.db.query(m.AvisoPedidoListoModel).join(m.OrdenPedidoModel,
            m.AvisoPedidoListoModel.pedido_id == m.OrdenPedidoModel.id).filter( #no esta visto
                m.AvisoPedidoListoModel.registro_usuario == registro, m.AvisoPedidoListoModel.visto.is_(False), #pertene al cliente
                m.AvisoPedidoListoModel.id <= ultimo,
                m.OrdenPedidoModel.registro_usuario == registro,
                or_(and_(m.AvisoPedidoListoModel.tipo=='cancelado', m.OrdenPedidoModel.estado_pedido=='cancelado'),
                    and_(m.AvisoPedidoListoModel.tipo=='listo', m.OrdenPedidoModel.estado_pedido.in_(['listo','prorroga']),
                         m.OrdenPedidoModel.entregado_en.is_(None), m.OrdenPedidoModel.cancelado_en.is_(None)))
            ).order_by(m.AvisoPedidoListoModel.id).all()
        #hasta_evento es un idenficador
        return {'hasta_evento': ultimo, 'hay_nuevos': bool(nuevos),
                'hay_listos':any(a.tipo=='listo' for a in nuevos),
                'avisos':[{'id':a.id,'pedido_id':a.pedido_id,'tipo':a.tipo} for a in nuevos]}

    #marca como vistos los avisos propios hasta ese identificador
    def reconocer(self, registro, hasta):
        self.db.execute(update(m.AvisoPedidoListoModel).where(m.AvisoPedidoListoModel.registro_usuario == registro,
            m.AvisoPedidoListoModel.id <= hasta).values(visto=True))
    
        self.db.commit()
        return self.estado(registro)
