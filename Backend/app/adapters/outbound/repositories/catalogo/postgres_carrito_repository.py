from app.domain.entities.catalogo.carrito import Carrito
from app.domain.ports.catalogo.carrito_repository import CarritoRepository as Repositorio
from app.infrastructure.database.models.catalogo.carrito import CarritoModel as Modelo

class PostgresRepository(Repositorio):
    def __init__(self,db): 
        self.db= db

    def obtener_todos(self):
        modelo=self.db.query(  #consultar base de datos con query y asignamos a una variable 
            Modelo     #la tabla que queremos consultar
        ).filter(Modelo.estado)  #filtra si el objeto está activo

        arreglo=[]   #arreglo de objetos del objeto

        for m in modelo:   #recorrer posiciones en el arreglo
            arreglo.append(  #agregar objeto a la lista
            Modelo(    #asignar objeto segun modelo
                registro_usuario= m.registro_usuario,
                estado = m.estado,
                creado_en = m.creado_en,
                id = m.id
                )
            )
        return arreglo


    def crear(self, clase: Carrito) -> Carrito:
        modelo= Modelo(
            registro_usuario = clase.registro_usuario,
            estado = clase.estado
        )

        try:
            self.db.add(modelo)
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise

        return Carrito(
            registro_usuario=  modelo.registro_usuario,
            estado= modelo.estado,
            creado_en= modelo.creado_en,
            id = modelo.id
        )
################################
    def obtener_por_id(self, id:int):
        modelo = self.db.query(Modelo).filter(Modelo.id == id).filter(Modelo.estado).first()

        if modelo is None:
            return False

        return Carrito(
            registro_usuario=  modelo.registro_usuario,
            estado= modelo.estado,
            creado_en= modelo.creado_en,
            id = modelo.id
        )
#################################################   
    def actualizar(self, clase: Modelo, id: int):
        modelo = self.db.query(Modelo).filter(Modelo.id == id).filter(Modelo.estado).first() 

        if modelo is None:
            return False

        modelo.registro_usuario = clase.registro_usuario
        modelo.estado = clase.estado

        try:
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise

        return Carrito(
            registro_usuario=  modelo.registro_usuario,
            estado= modelo.estado,
            creado_en= modelo.creado_en,
            id = modelo.id
        )


    def eliminar(self, id:int):
        modelo = self.db.query(Modelo).filter(Modelo.id == id).first() 

        if modelo is None:
            return False

        modelo.estado = False
        self.db.commit()
        self.db.refresh(modelo)

        return True
        