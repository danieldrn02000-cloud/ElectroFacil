from sqlalchemy import case, func
from sqlalchemy.dialects.postgresql import insert
from app.infrastructure.database import models as m
from app.domain.ports.pedido.avisos_pedido_repository import AvisosPedidoRepository


# Reconocer un módulo no consume los avisos del otro ni los de otro trabajador.
class PostgresAvisosReembolsoRepository(AvisosPedidoRepository):
    def __init__(self, db):
        self.db = db

    def estado(self, registro):
        #se obtiene el ultimo aviso de la tabla avisos de reembolso
        ultimo = self.db.query(func.max(m.AvisoReembolsoModel.id)).scalar() or 0
        lectura = self.db.get(m.LecturaAvisosReembolsoModel, registro)
        desde = lectura.ultimo_evento if lectura else 0
        
        # Acotar la instantánea: un commit entre ambas consultas pertenece al siguiente resumen.
        avisos = (self.db.query(m.AvisoReembolsoModel).filter(m.AvisoReembolsoModel.id > desde, m.AvisoReembolsoModel.id <= ultimo)
                  .order_by(m.AvisoReembolsoModel.id).all())
        
        return {'hasta_evento': ultimo, 'hay_nuevos': ultimo > desde,
                'avisos': [{'id': a.id, 'reembolso_id': a.reembolso_id} for a in avisos]}

    def reconocer(self, registro, hasta):
        hasta = min(hasta, self.estado(registro)['hasta_evento'])
        
        tabla = m.LecturaAvisosReembolsoModel
        self.db.execute(insert(tabla).values(registro=registro, ultimo_evento=hasta).on_conflict_do_update(
            index_elements=[tabla.registro],
            set_={'ultimo_evento': case((tabla.ultimo_evento > hasta, tabla.ultimo_evento), else_=hasta)}))
        
        self.db.commit()
        return self.estado(registro)
