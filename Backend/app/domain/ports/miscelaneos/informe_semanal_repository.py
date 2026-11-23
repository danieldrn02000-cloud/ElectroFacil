from abc import ABC, abstractmethod
from app.domain.policies.informe_semanal import PeriodoSemanal


class InformeSemanalRepository(ABC):
    @abstractmethod
    def obtener(self, periodo: PeriodoSemanal) -> dict:
        pass
