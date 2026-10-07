from app.domain.entities.catalogo.categoria import Categoria
from app.domain.ports.catalogo.categoria_repository import CategoriaRepository
from app.infrastructure.database.models.catalogo.categoria import CategoriaModel

class PostgresCategoriaRepostory(CategoriaRepository):
    def __init__(self,db): 
        self.db= db

    def obtener_todos(self):
        categorias_model=self.db.query(  #consultar base de datos con query y asignamos a una variable que se llama categorias_model
            CategoriaModel     #la tabla que queremos consultar
        ).filter(CategoriaModel.activa)   #filtra si la categoria está activa

        categorias=[]   #arreglo de objetos de categoria

        for c in categorias_model:   #recorrer posiciones en el arreglo
            categorias.append(  #agregar objeto a la lista
            Categoria(    #asignar objeto Categoria
                id= c.id,
                nombre = c.nombre,
                activa = c.activa
                )
            )
        return categorias


    def crear(self, categoria: Categoria) -> Categoria:
        modelo= CategoriaModel(
            nombre= categoria.nombre,
            activa = categoria.activa
        )
        try:
            self.db.add(modelo)
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise

        return Categoria(
            id = modelo.id,
            nombre= modelo.nombre,
            activa= modelo.activa
        )
################################
    def obtener_por_id(self, id:int):
        modelo = self.db.query(CategoriaModel).filter(CategoriaModel.id == id).filter(CategoriaModel.activa).first()

        if modelo is None:
            return False

        
        return Categoria(
            id = modelo.id,
            nombre= modelo.nombre,
            activa= modelo.activa
        )
#################################################   
    def actualizar(self, categoria: Categoria, id: int):
        modelo = self.db.query(CategoriaModel).filter(CategoriaModel.id == id).filter(CategoriaModel.activa).first() 

        if modelo is None:
            return False

        modelo.nombre = categoria.nombre
        modelo.activa = categoria.activa

        try:
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise

        return Categoria(
            id = modelo.id,
            nombre= modelo.nombre,
            activa = modelo.activa
        )


    def eliminar(self, id:int):
        modelo = self.db.query(CategoriaModel).filter(CategoriaModel.id == id).first() 

        if modelo is None:
            return False

        modelo.activa = False
        self.db.commit()
        self.db.refresh(modelo)

        return True
        