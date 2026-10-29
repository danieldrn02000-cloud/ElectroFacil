from abc import ABC, abstractmethod


# Puerto de lectura: proyecciones públicas acotadas a la identidad autenticada.
class LecturasRepository(ABC):
    @abstractmethod
    def listar(self, recurso: str, registro: int, rol: str, limite: int, desplazamiento: int) -> list[dict]:
        raise NotImplementedError
