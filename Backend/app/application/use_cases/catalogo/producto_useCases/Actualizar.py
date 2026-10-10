from app.domain.entities.catalogo.producto import Producto as Entidad
from app.domain.ports.catalogo.producto_repository import ProductoRepository as Repository

class Actualizar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, cambios: dict) -> Entidad:
        if not cambios:
            raise ValueError("Envia al menos un cambio")
        permitidos = ('nombre', 'precio', 'categoria_id', 'stock_fisico', 'stock_referencia', 'descripcion', 'imagen_url', 'doc_tecnico_url', 'porcentaje_escasez', 'activo', 'stock_reservado')
        if any(campo not in permitidos for campo in cambios):
            raise ValueError("Campo no modificable")
        if any(valor is None and campo not in ['descripcion', 'imagen_url', 'doc_tecnico_url'] for campo, valor in cambios.items()):
            raise ValueError("El campo no admite null")
        actual = self.repositorio.obtener_por_id(id)
        if actual is None:
            raise LookupError("Registro no encontrado")
        datos = vars(actual).copy()
        datos.update(cambios)
        if not datos['nombre'].strip() or datos['categoria_id'] <= 0:
            raise ValueError('Nombre y categoria requeridos')
        if datos['precio'] <= 0 or not datos['precio'].is_finite():
            raise ValueError('Precio invalido')
        if not 0 <= datos['porcentaje_escasez'] <= 100:
            raise ValueError('Porcentaje invalido')
        if datos['stock_fisico'] < 0 or datos['stock_referencia'] < 0 or not 0 <= datos['stock_reservado'] <= datos['stock_fisico']:
            raise ValueError('Existencias invalidas')
        datos['stock_disponible'] = datos['stock_fisico'] - datos['stock_reservado']
        entidad = Entidad(**datos)
        return self.repositorio.actualizar(entidad, id)
