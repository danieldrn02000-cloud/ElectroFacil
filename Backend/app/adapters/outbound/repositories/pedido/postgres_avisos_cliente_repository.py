from sqlalchemy import func, update
from app.domain.ports.pedido.avisos_pedido_repository import AvisosPedidoRepository
from app.infrastructure.database import models as m

# Cada consulta y reconocimiento se limita al dueño; los pedidos terminales ya no avisan.
class PostgresAvisosClienteRepository(AvisosPedidoRepository):
    def __init__(self, db): self.db = db
    def estado(self, registro):
        ultimo = self.db.query(func.max(m.AvisoPedidoListoModel.id)).filter_by(registro_usuario=registro).scalar() or 0
        nuevo = self.db.query(m.AvisoPedidoListoModel.id).join(m.OrdenPedidoModel,
            m.AvisoPedidoListoModel.pedido_id == m.OrdenPedidoModel.id).filter(
                m.AvisoPedidoListoModel.registro_usuario == registro, m.AvisoPedidoListoModel.visto.is_(False),
                m.OrdenPedidoModel.registro_usuario == registro, m.OrdenPedidoModel.estado_pedido.in_(['listo','prorroga']),
                m.OrdenPedidoModel.entregado_en.is_(None), m.OrdenPedidoModel.cancelado_en.is_(None)).first()
        return {'hasta_evento': ultimo, 'hay_nuevos': nuevo is not None}
    def reconocer(self, registro, hasta):
        self.db.execute(update(m.AvisoPedidoListoModel).where(m.AvisoPedidoListoModel.registro_usuario == registro,
            m.AvisoPedidoListoModel.id <= hasta).values(visto=True))
        self.db.commit()
        return self.estado(registro)
