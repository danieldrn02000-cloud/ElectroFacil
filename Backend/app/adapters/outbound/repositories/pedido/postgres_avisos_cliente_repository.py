from sqlalchemy import func, update
from app.domain.ports.pedido.avisos_pedido_repository import AvisosPedidoRepository
from app.infrastructure.database import models as m

# Cada consulta y reconocimiento se limita al dueño; los pedidos terminales ya no avisan.
class PostgresAvisosClienteRepository(AvisosPedidoRepository):
    def __init__(self, db): self.db = db

    #hace dos consultas
    def estado(self, registro):
        #obtiene el ultimo identificador de aviso perteneciente a la cuenta del registro
        ultimo = self.db.query(func.max(m.AvisoPedidoListoModel.id)).filter_by(registro_usuario=registro).scalar() or 0
        #luego busca si existe al menos un aviso que cumpla estas condiciones
        nuevo = self.db.query(m.AvisoPedidoListoModel.id).join(m.OrdenPedidoModel,
            m.AvisoPedidoListoModel.pedido_id == m.OrdenPedidoModel.id).filter( #no esta visto
                m.AvisoPedidoListoModel.registro_usuario == registro, m.AvisoPedidoListoModel.visto.is_(False), #pertene al cliente
                m.OrdenPedidoModel.registro_usuario == registro, m.OrdenPedidoModel.estado_pedido.in_(['listo','prorroga']),#pedido tambien pertence al cliente
                m.OrdenPedidoModel.entregado_en.is_(None), m.OrdenPedidoModel.cancelado_en.is_(None)).first()#el pedido esta listo o en prorroga
        #hasta_evento es un idenficador
        return {'hasta_evento': ultimo, 'hay_nuevos': nuevo is not None} 

    #marca como vistos los avisos propios hasta ese identificador
    def reconocer(self, registro, hasta):
        self.db.execute(update(m.AvisoPedidoListoModel).where(m.AvisoPedidoListoModel.registro_usuario == registro,
            m.AvisoPedidoListoModel.id <= hasta).values(visto=True))
    
        self.db.commit()
        return self.estado(registro)
