from app.domain.ports.pago.pago_virtual_repository import PagoVirtualRepository as Repository
from app.domain.entities.pago.pago_virtual import PagoVirtual as Entidad

class ObtenerTodos:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    #dict es una estructura de datos integrada que permite utilizar pares clave-valor
    def ejecutar(self, limite: int = 100, desplazamiento: int = 0, filtros: dict | None = None):
        return self.repositorio.obtener_todos(limite, desplazamiento, filtros)
