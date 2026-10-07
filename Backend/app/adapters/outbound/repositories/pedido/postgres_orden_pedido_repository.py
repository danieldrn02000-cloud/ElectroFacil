from app.domain.entities.pedido.orden_pedido import OrdenPedido as Entidad
from app.domain.ports.pedido.orden_pedido_repository import OrdenPedidoRepository as Repositorio
from app.infrastructure.database.models.pedido.orden_pedido import OrdenPedidoModel as Modelo


def conversionModeloEntidad(modelo: Modelo) -> Entidad:
        return Entidad(
            registro_usuario= modelo.registro_usuario,
            franja_id= modelo.franja_id,
            metodo_pago= modelo.metodo_pago,
            total = modelo.total,
            clave_idempotencia=  modelo.clave_idempotencia,
            estado_pedido= modelo.estado_pedido,
            estado_pago= modelo.estado_pago,
            creado_en= modelo.creado_en,
            listo_en= modelo.listo_en,
            limite_retiro= modelo.limite_retiro,
            limite_prorroga= modelo.limite_prorroga,
            entregado_en= modelo.entregado_en,
            cancelado_en= modelo.cancelado_en,
            motivo_cancelacion= modelo.motivo_cancelacion,
            id = modelo.id
        )

def conversionClaseModelo(clase: Entidad) -> Modelo:
        return Modelo(
            registro_usuario = clase.registro_usuario,
            franja_id = clase.franja_id,
            metodo_pago = clase.metodo_pago,
            total = clase.total,
            clave_idempotencia = clase.clave_idempotencia
        )


##################################################################
class PostgresRepository(Repositorio):
    def __init__(self,db): 
        self.db= db

    def obtener_todos(self):
        modelo=self.db.query(  #consultar base de datos con query y asignamos a una variable 
            Modelo     #la tabla que queremos consultar
        ).filter()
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

        if modelo is None :
            return False

        return conversionModeloEntidad(modelo)
#################################################   
    def actualizar(self, clase: Entidad, id: int):
        modelo = self.db.get( Modelo,id)
        if modelo is None :
            return False
        
        modelo.estado_pedido  = clase.estado_pedido
        modelo.estado_pago = clase.estado_pago
        
        modelo.listo_en = clase.listo_en
        
        modelo.limite_retiro = clase.limite_retiro
        modelo.limite_prorroga = clase.limite_prorroga
        modelo.entregado_en = clase.entregado_en
        modelo.cancelado_en = clase.cancelado_en
        modelo.motivo_cancelacion = clase.motivo_cancelacion
       
        self.db.commit() 
        self.db.refresh(modelo)

        return conversionModeloEntidad(modelo)

