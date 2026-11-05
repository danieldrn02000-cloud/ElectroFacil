import json
from app.domain.ports.catalogo.abastecimiento_repository import AbastecimientoRepository
from app.domain.policies.stock_referencia import validar_referencia, porcentaje_referencia
from app.infrastructure.database import models as m

# Usuario y producto bloqueados: no perder ventas o ajustes concurrentes.
class PostgresAbastecimientoRepository(AbastecimientoRepository):
    def __init__(self, db):
        self.db = db

    def registrar(self, actor, producto_id, delta, referencia, clave):
        solicitud = {'producto_id': producto_id, 'delta': delta, 'referencia': referencia}
        operacion = f'abastecimiento:{actor.registro}:{clave}'
    
        try:
            usuario = self.db.query(m.UsuarioModel).filter_by(registro=actor.registro).populate_existing().with_for_update().one()
    
            if usuario.estado != 'activo' or usuario.rol not in {'trabajador', 'administrador'}:
                raise PermissionError('Solo el personal activo puede registrar movimientos.')
            anterior = self.db.query(m.MovimientoInventarioModel).filter_by(clave_operacion=operacion).one_or_none()
    
            if anterior:
                if json.loads(anterior.motivo)['solicitud'] != solicitud:
                    raise ValueError('La clave ya se utilizó con otros datos. Recarga antes de registrar otro movimiento.')
                self.db.commit()
                return {'id': anterior.id, 'duplicado': True}
    
            producto = self.db.query(m.ProductoModel).filter_by(id=producto_id).populate_existing().with_for_update().one_or_none()
    
            if not producto or not producto.activo:
                raise LookupError('Producto activo no encontrado.')
    
            categoria = self.db.get(m.CategoriaModel, producto.categoria_id)
            if not categoria or not categoria.activa:
                raise ValueError('La categoría ya no está activa.')
            fisico = producto.stock_fisico + delta
    
            if not 0 <= producto.stock_reservado <= fisico <= 2147483647:
                raise ValueError('El stock físico resultante no puede ser negativo ni menor al reservado.')
            antes = producto.stock_referencia
    
            if referencia is not None:
                producto.stock_referencia = validar_referencia(referencia, fisico)
    
            producto.stock_fisico = fisico
            producto.stock_disponible = fisico - producto.stock_reservado
            producto.porcentaje_escasez = porcentaje_referencia(producto.stock_referencia, fisico)
    
            movimiento = m.MovimientoInventarioModel(producto_id=producto_id,
                tipo='abastecimiento' if delta > 0 else 'retiro', delta_fisico=delta, delta_reservado=0,
                motivo=json.dumps({'solicitud': solicitud, 'referencia_anterior': antes, 'referencia_nueva': producto.stock_referencia}),
                clave_operacion=operacion, responsable_registro=actor.registro)
    
            self.db.add(movimiento)
            self.db.flush()
            resultado = {'id': movimiento.id, 'stock_fisico': fisico, 'stock_referencia': producto.stock_referencia, 'duplicado': False}
            self.db.commit()
            return resultado
        except Exception:
            self.db.rollback()
            raise
