
from app.domain.entities.catalogo.producto import Producto
from app.domain.ports.catalogo.producto_repository import ProductoRepository
from decimal import Decimal
class Crear() :
    def __init__(self, repositorio: ProductoRepository):
        self.repositorio = repositorio

    def ejecutar(
            self,
            nombre: str,
            descripcion: str | None,
            precio: float,
            categoria_id: int,
            stock_fisico: float,
            stock_referencia: float,
            porcentaje_escasez: Decimal ,
            imagen_url: str | None,
            doc_tecnico_url: str | None
    ) -> Producto:
        if not nombre.strip():
            raise ValueError("El nombre no debe estar vacio")
        if not categoria_id:
            raise ValueError("El producto debe tener una categoria")
        if not precio or precio <= 0:
            raise ValueError("El precio debe ser mayor a cero")
        if stock_fisico < 0:
            raise ValueError("El stock fisico no puede ser negativo")
        if stock_referencia < 0:
            raise ValueError("El stock de referencia no puede ser negativo")

        if porcentaje_escasez == 0:
            porcentaje_escasez = 15

        producto = Producto(
            id= None,
            nombre= nombre,
            descripcion= descripcion,
            precio= precio,
            activo= True,
            stock_fisico= stock_fisico,
            stock_referencia= stock_referencia,
            stock_reservado= 0,
            stock_disponible= stock_fisico,
            porcentaje_escasez= porcentaje_escasez,
            imagen_url= imagen_url,
            doc_tecnico_url= doc_tecnico_url,
            categoria_id= categoria_id
        )

        return self.repositorio.crear(producto)