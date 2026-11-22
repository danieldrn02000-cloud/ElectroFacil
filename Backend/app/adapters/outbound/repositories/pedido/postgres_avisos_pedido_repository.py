from app.domain.ports.pedido.avisos_pedido_repository import AvisosPedidoRepository
from sqlalchemy import func
from sqlalchemy.dialects.postgresql import insert
from app.infrastructure.database import models as m

# Cursor individual: cerrar un aviso visual no equivale a haber abierto Pedidos.
class PostgresAvisosPedidoRepository(AvisosPedidoRepository):
    def __init__(self, db): self.db=db
    
    def estado(self, registro):
        #obtiene ultimo aviso de la tablar avisio pedido
        ultimo=self.db.query(func.max(m.AvisoPedidoModel.id)).scalar() or 0
        #obtiene lectura de la tabla lectura avisos
        lectura=self.db.get(m.LecturaAvisosPedidoModel,registro)
        avisos = self.db.query(m.AvisoPedidoModel).filter(m.AvisoPedidoModel.id > (lectura.ultimo_evento if lectura else 0), m.AvisoPedidoModel.id <= ultimo).order_by(m.AvisoPedidoModel.id).all()
        #retorna a ver si avisos
        return {'hasta_evento':ultimo,'hay_nuevos':ultimo > (lectura.ultimo_evento if lectura else 0),
            'avisos': [{'id': a.id, 'pedido_id': a.pedido_id, 'tipo': a.tipo} for a in avisos]}
    
    def reconocer(self, registro, hasta):
        estado=self.estado(registro)
        hasta=min(hasta,estado['hasta_evento']) 
        
        tabla=m.LecturaAvisosPedidoModel
        self.db.execute(insert(tabla).values(registro=registro,ultimo_evento=hasta).on_conflict_do_update(
            index_elements=[tabla.registro],set_={'ultimo_evento':func.greatest(tabla.ultimo_evento,hasta)}))
        
        self.db.commit()
        return self.estado(registro)
