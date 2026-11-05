from datetime import datetime, timezone
from app.domain.ports.catalogo.carrito_actual_repository import CarritoActualRepository
from app.domain.policies.horarios_recoleccion import horarios_recoleccion
from app.domain.policies.carrito_y_mostrador import METODOS_MOSTRADOR


# La aplicación coordina el carrito; el repositorio garantiza propiedad, bloqueos y atomicidad.
class GestionarCarrito:
    def __init__(self, repo: CarritoActualRepository):
        self.repo = repo

    def obtener(self, actor): return self.repo.obtener(actor)

    def agregar(self, actor, producto_id, cantidad): return self.repo.agregar(actor, producto_id, cantidad)

    def cambiar(self, actor, item_id, delta): return self.repo.cambiar(actor, item_id, delta)

    def quitar(self, actor, item_id): return self.repo.quitar(actor, item_id)

    def horarios(self):
        datos = horarios_recoleccion()
        ocupadas = self.repo.franjas_no_disponibles()
        for fecha in datos["fechas"]:
            fecha["horas"] = [h for h in fecha["horas"] if f'{fecha["fecha"]}T{h}' not in ocupadas]
        datos["fechas"] = [f for f in datos["fechas"] if f["horas"]]
        return datos

    def vender(self, actor, carrito_id, revision, metodo):
        if actor.rol not in {'trabajador', 'administrador'}:
            raise PermissionError('La creación de pedidos de cliente todavía no está habilitada.')
        
        if metodo not in METODOS_MOSTRADOR:
            raise ValueError('Selecciona efectivo o tarjeta.')
        return self.repo.vender_mostrador(actor, carrito_id, revision, METODOS_MOSTRADOR[metodo], datetime.now(timezone.utc))
