from app.domain.entities.pedido.historial_pedido import HistorialPedido as Entidad
from app.domain.ports.pedido.historial_pedido_repository import HistorialPedidoRepository as Repositorio
from app.infrastructure.database.models.pedido.historial_pedido import HistorialPedidoModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
        return Entidad(
            orden_pedido_id= modelo.orden_pedido_id,
            tipo_evento= modelo.tipo_evento,
            clave_evento= modelo.clave_evento,
            usuario_id= modelo.usuario_id,
            creado_en= modelo.creado_en,
            id = modelo.id,
            activo = modelo.activo
        )

def conversionClaseModelo(clase: Entidad) -> Modelo:
        return Modelo(
            orden_pedido_id= clase.orden_pedido_id,
            tipo_evento= clase.tipo_evento,
            clave_evento= clase.clave_evento,
            usuario_id= clase.usuario_id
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

    def eliminar(self, id:int):
        modelo = self.db.get( Modelo,id)

        if modelo is None or modelo.activo == False:
            return False

        modelo.activo = False
        self.db.commit()
        self.db.refresh(modelo)

        return True
        