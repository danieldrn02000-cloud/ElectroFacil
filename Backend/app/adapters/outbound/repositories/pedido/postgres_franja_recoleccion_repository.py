from app.domain.entities.pedido.franja_recoleccion import FranjaRecoleccion as Entidad
from app.domain.ports.pedido.franja_recoleccion_repository import FranjaRecoleccionRepository as Repositorio
from app.infrastructure.database.models.catalogo.franja_recolecion import FranjaRecoleccionModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
        return Entidad(
            inicio = modelo.inicio,
            cupo = modelo.cupo,
            id = modelo.id,
            activo= modelo.activo
        )

def conversionClaseModelo(clase: Entidad) -> Modelo:
        return Modelo(
            inicio = clase.inicio,
            cupo= clase.cupo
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
        
        modelo.cupo = clase.cupo
        
        self.db.commit()
        self.db.refresh(modelo)

        return conversionModeloEntidad(modelo)


    def eliminar(self, id:int):
        modelo = self.db.get( Modelo,id)

        if modelo is None or modelo.activo == False:
            return False

        modelo.activo = False
        self.db.commit()
        self.db.refresh(modelo)

        return True
        