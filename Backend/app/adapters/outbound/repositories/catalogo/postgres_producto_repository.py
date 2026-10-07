from app.domain.entities.catalogo.producto import Producto
from app.domain.ports.catalogo.producto_repository import ProductoRepository
from app.infrastructure.database.models.catalogo.producto import ProductoModel

class PostgresProductoRepository(ProductoRepository):
    def __init__(self,db): 
        self.db= db

    def obtener_todos(self):
        productos_model=self.db.query(  #consultar base de datos con query y asignamos a una variable que se llama productos_model
            ProductoModel     #la tabla que queremos consultar
        ).filter(ProductoModel.activo)   #filtra si el producto está activo

        productos=[]   #arreglo de objetos de producto

        for p in productos_model:   #recorrer posiciones en el arreglo
            productos.append(  #agregar objeto a la lista
            Producto(    #asignar objeto Producto
                id= p.id,
                nombre = p.nombre,
                descripcion = p.descripcion,
                precio = p.precio,
                activo = p.activo,
                stock_fisico = p.stock_fisico,
                stock_referencia = p.stock_referencia,
                porcentaje_escasez = p.porcentaje_escasez,
                imagen_url = p.imagen_url,
                doc_tecnico_url = p.doc_tecnico_url,
                categoria_id = p.categoria_id,
                stock_reservado = p.stock_reservado,
                stock_disponible= p.stock_disponible
                )
            )
        return productos


    def crear(self, producto: Producto) -> Producto:
        modelo= ProductoModel(
            id= producto.id,
            nombre= producto.nombre,
            descripcion= producto.descripcion or None,
            precio= producto.precio,
            activo= producto.activo,
            stock_fisico= producto.stock_fisico,
            stock_referencia= producto.stock_referencia,
            imagen_url= producto.imagen_url,
            doc_tecnico_url= producto.doc_tecnico_url,
            categoria_id= producto.categoria_id,
            stock_reservado = producto.stock_reservado,
            stock_disponible= producto.stock_disponible,
            porcentaje_escasez= producto.porcentaje_escasez
        )

        try:
            self.db.add(modelo)
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise

        return Producto(
            id = modelo.id,
            nombre= modelo.nombre,
            descripcion= modelo.descripcion,
            precio= modelo.precio,
            activo= modelo.activo,
            stock_fisico= modelo.stock_fisico,
            stock_referencia= modelo.stock_referencia,
            porcentaje_escasez= modelo.porcentaje_escasez,
            imagen_url= modelo.imagen_url,
            doc_tecnico_url= modelo.doc_tecnico_url,
            categoria_id= modelo.categoria_id,
            stock_reservado = modelo.stock_reservado,
            stock_disponible= modelo.stock_disponible
        )
################################
    def obtener_por_id(self, id:int):
        modelo = self.db.query(ProductoModel).filter(ProductoModel.id == id).filter(ProductoModel.activo).first()

        if modelo is None:
            return False

        return Producto(
            id = modelo.id,
            nombre= modelo.nombre,
            descripcion= modelo.descripcion,
            precio= modelo.precio,
            activo= modelo.activo,
            stock_fisico= modelo.stock_fisico,
            stock_referencia= modelo.stock_referencia,
            porcentaje_escasez= modelo.porcentaje_escasez,
            imagen_url= modelo.imagen_url,
            doc_tecnico_url= modelo.doc_tecnico_url,
            categoria_id= modelo.categoria_id,
            stock_reservado = modelo.stock_reservado,
            stock_disponible= modelo.stock_disponible            
        )
#################################################    
    def actualizar(self, producto: Producto, id: int):
        modelo = self.db.query(ProductoModel).filter(ProductoModel.id == id).filter(ProductoModel.activo).first() 

        if modelo is None:
            return False

        modelo.nombre = producto.nombre
        modelo.descripcion = producto.descripcion 
        modelo.precio = producto.precio
        modelo.stock_fisico = producto.stock_fisico
        modelo.stock_referencia = producto.stock_referencia
        modelo.imagen_url = producto.imagen_url 
        modelo.doc_tecnico_url = producto.doc_tecnico_url
        modelo.categoria_id = producto.categoria_id
        modelo.stock_reservado = producto.stock_reservado
        modelo.stock_disponible = producto.stock_disponible
        modelo.porcentaje_escasez = producto.porcentaje_escasez

        self.db.commit()
        self.db.refresh(modelo)

        return Producto(
            id = modelo.id,
            nombre= modelo.nombre,
            descripcion= modelo.descripcion,
            precio= modelo.precio,
            activo= modelo.activo,
            stock_fisico= modelo.stock_fisico,
            stock_referencia= modelo.stock_referencia,
            porcentaje_escasez= modelo.porcentaje_escasez,
            imagen_url= modelo.imagen_url,
            doc_tecnico_url= modelo.doc_tecnico_url,
            categoria_id= modelo.categoria_id,
            stock_reservado = modelo.stock_reservado,
            stock_disponible= modelo.stock_disponible
        )


    def eliminar(self, id:int):
        modelo = self.db.query(ProductoModel).filter(ProductoModel.id == id).first() 

        if modelo is None:
            return False

        modelo.activo = False
        self.db.commit()
        self.db.refresh(modelo)

        return True
        