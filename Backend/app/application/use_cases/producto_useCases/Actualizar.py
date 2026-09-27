from sqlalchemy import Null, null

from app.domain.entities.producto import Producto
from app.domain.ports.producto_repository import ProductoRepository

class Actualizar() :
    def __init__(self, repositorio: ProductoRepository):
        self.repositorio = repositorio

    def ejecutar(
            self,
            id: int,
            nombre: str,
            descripcion: str | None,
            precio: float,
            categoria_id: int,
            stock_fisico: float,
            stock_referencia: float,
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

        porcentaje_escasez = stock_referencia * 0.15  # Calcular el 15% del stock de referencia

        producto = Producto(
            id= id,
            nombre= nombre,
            descripcion= descripcion,
            precio= precio,
            activo= True,
            stock_fisico= stock_fisico,
            stock_referencia= stock_referencia,
            porcentaje_escasez= porcentaje_escasez,
            imagen_url= imagen_url,
            doc_tecnico_url= doc_tecnico_url,
            categoria_id= categoria_id
        )

        return self.repositorio.actualizar(producto, id)