from datetime import datetime, timezone

from app.domain.entities.miscelaneos.sugerencias import Sugerencia
from app.domain.ports.miscelaneos.sugerencias_repository import SugerenciaRepository
from app.domain.policies.permisos_sugerencias import autorizar_envio_sugerencia, normalizar_opinion


# La identidad autenticada solo aporta su rol; no se incorpora a la sugerencia.
class Crear:
    def __init__(self, repositorio: SugerenciaRepository):
        self.repositorio = repositorio

    def ejecutar(self, opinion: str, *, rol_responsable: str) -> Sugerencia:
        autorizar_envio_sugerencia(rol_responsable)
        entidad = Sugerencia(opinion=normalizar_opinion(opinion), fecha=datetime.now(timezone.utc))
        return self.repositorio.crear(entidad)
