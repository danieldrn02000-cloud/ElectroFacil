from app.domain.ports.miscelaneos.informes_repository import InformeRepository as Repository

class ObtenerArchivo:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        informe = self.repositorio.obtener_por_id(id)
        return informe.archivo if informe is not None else None
