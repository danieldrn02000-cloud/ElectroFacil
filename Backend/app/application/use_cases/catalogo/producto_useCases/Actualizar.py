
from decimal import Decimal
from app.domain.entities.catalogo.producto import Producto
from app.domain.ports.catalogo.producto_repository import ProductoRepository

class Actualizar() :
    def __init__(self, repositorio: ProductoRepository):
        self.repositorio = repositorio

    def ejecutar(
            self,
            id: int,
            nombre: str,
            descripcion: str | None,
            precio: Decimal,
            categoria_id: int,
            stock_fisico: int,
            stock_referencia: int,
            stock_reservado: int ,
            porcentaje_escasez: Decimal,
            imagen_url: str | None,
            doc_tecnico_url: str | None,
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

        stock_disponible = stock_fisico - stock_reservado

        producto = Producto(
            id= id,
            nombre= nombre,
            descripcion= descripcion,
            precio= precio,
            activo= True,
            stock_fisico= stock_fisico,
            stock_referencia= stock_referencia,
            stock_disponible= stock_disponible,
            stock_reservado= stock_reservado,
            porcentaje_escasez= porcentaje_escasez,
            imagen_url= imagen_url,
            doc_tecnico_url= doc_tecnico_url,
            categoria_id= categoria_id
        )

        return self.repositorio.actualizar(producto, id)