from app.domain.ports.miscelaneos.informe_semanal_repository import InformeSemanalRepository
from app.domain.policies.informe_semanal import periodo_semanal, construir_informe


class ConsultarSemanal:
    def __init__(self, repo: InformeSemanalRepository): self.repo = repo

    def ejecutar(self, actor, semana=None, ahora=None):
        if actor.rol not in {'administrador', 'trabajador'}:
            raise PermissionError('Solo el personal puede consultar los informes semanales.')
        periodo = periodo_semanal(semana, ahora)
        return construir_informe(periodo, self.repo.obtener(periodo))
