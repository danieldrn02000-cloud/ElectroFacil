from app.domain.entities.catalogo.producto import Producto as Entidad
from app.domain.ports.catalogo.producto_repository import ProductoRepository as Repository
from decimal import Decimal

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        nombre: str,
        precio: Decimal,
        categoria_id: int,
        stock_fisico: int,
        descripcion: str | None = None,
        imagen_url: str | None = None,
        doc_tecnico_url: str | None = None,
        porcentaje_escasez: Decimal = Decimal("15"),
        activo: bool = True,
    ) -> Entidad:
        datos = {
            "nombre": nombre,
            "precio": precio,
            "categoria_id": categoria_id,
            "stock_fisico": stock_fisico,
            "descripcion": descripcion,
            "imagen_url": imagen_url,
            "doc_tecnico_url": doc_tecnico_url,
            "porcentaje_escasez": porcentaje_escasez,
            "activo": activo,
        }
        datos["stock_reservado"] = 0
        if not datos['nombre'].strip() or datos['categoria_id'] <= 0:
            raise ValueError('Nombre y categoria requeridos')
        
        if datos['precio'] <= 0 or not datos['precio'].is_finite():
            raise ValueError('Precio invalido')
        if not 0 <= datos['porcentaje_escasez'] <= 100:
            raise ValueError('Porcentaje invalido')
        if datos['stock_fisico'] < 0 :
            raise ValueError('Existencias invalidas')

        datos['stock_referencia'] = datos['stock_fisico'] * datos['porcentaje_escasez'] / 100
        datos['stock_disponible'] = datos['stock_fisico'] - datos['stock_reservado']
        datos["id"] = None
        entidad = Entidad(**datos)
        return self.repositorio.crear(entidad)
