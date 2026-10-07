from app.domain.entities.catalogo.item_carrito import ItemCarrito as Entidad
from app.domain.ports.catalogo.item_carrito_repository import ItemCarritoRepository as Repositorio
from app.infrastructure.database.models.catalogo.carritoItem import ItemCarritoModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
        return Entidad(
            carrito_id=  modelo.carrito_id,
            producto_id= modelo.producto_id,
            cantidad= modelo.cantidad,
            activo= modelo.activo,
            id = modelo.id
        )

def conversionClaseModelo(clase: Entidad) -> Modelo:
        return Modelo(
            carrito_id = clase.carrito_id,
            producto_id = clase.producto_id,
            cantidad = clase.cantidad,
            activo = clase.activo
        )


##################################################################
class PostgresRepository(Repositorio):
    def __init__(self,db): 
        self.db= db

    def obtener_todos(self):
        modelo=self.db.query(  #consultar base de datos con query y asignamos a una variable 
            Modelo     #la tabla que queremos consultar
        ).filter(Modelo.activo) 
        arreglo=[]   #arreglo de objetos del objeto

        for m in modelo:   #recorrer posiciones en el arreglo
            arreglo.append(  #agregar objeto a la lista
                conversionModeloEntidad(m)
            )
        return arreglo
################################################
    def crear(self, clase: Entidad) -> Entidad:
        modelo= conversionClaseModelo(clase)
        try:
            self.db.add(modelo)
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise

        return conversionModeloEntidad(modelo)
###############################################
    def obtener_por_id( self, id:int):
        modelo = self.db.get( Modelo,id)

        if modelo is None or modelo.activo == False:
            return False

        return conversionModeloEntidad(modelo)
#################################################   
    def actualizar(self, clase: Entidad, id: int):
        modelo = self.db.get( Modelo,id)
        if modelo is None or modelo.activo == False:
            return False
        
        modelo.cantidad = clase.cantidad

        try:
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise

        return conversionModeloEntidad(modelo)


    def eliminar(self, id:int):
        modelo = self.db.get( Modelo,id)

        if modelo is None or modelo.activo == False:
            return False

        modelo.activo = False
        self.db.commit()
        self.db.refresh(modelo)

        return True
        