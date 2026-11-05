from app.domain.ports.catalogo.abastecimiento_repository import AbastecimientoRepository
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo

# El rol proviene de la identidad autenticada; los límites se comprueban también bajo bloqueo.
class RegistrarMovimientoStock:
    def __init__(self, repositorio: AbastecimientoRepository):
        self.repositorio = repositorio

    def ejecutar(self, actor, producto_id, delta, referencia, clave):
        autorizar_gestion_catalogo(actor.rol)
        
        if type(delta) is not int or delta == 0:
            raise ValueError('Indica una cantidad de unidades distinta de cero.')
        return self.repositorio.registrar(actor, producto_id, delta, referencia, clave)
