from app.domain.ports.pedido.franja_recoleccion_repository import FranjaRecoleccionRepository
from app.application.use_cases.pedido.franja_recoleccion_UC.Crear import Crear
from app.application.use_cases.pedido.franja_recoleccion_UC.Actualizar import Actualizar

# Coordinación de los casos existentes dentro de la transacción del pedido.
# El adaptador prepara la exclusión por inicio y proporciona la búsqueda bloqueada.
class ReservarFranja:
    def __init__(self, repo: FranjaRecoleccionRepository):
        self.repo = repo

    def ejecutar(self, inicio):
        actual = self.repo.obtener_por_inicio_bloqueado(inicio)
        if actual:
            if not actual.activo:
                raise ValueError('La franja ya no está disponible.')
            return Actualizar(self.repo).ejecutar(actual.id, {'cupo': 1})
        return Crear(self.repo).ejecutar(inicio.date(), inicio.timetz().replace(tzinfo=None), 1)
