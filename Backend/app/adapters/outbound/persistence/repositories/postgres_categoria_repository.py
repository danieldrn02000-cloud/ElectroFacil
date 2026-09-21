from app.domain.entities.categoria import Categoria
from app.domain.ports.categoria_repository import CategoriaRepository
from app.infrastructure.database.models.categoria import CategoriaModel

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