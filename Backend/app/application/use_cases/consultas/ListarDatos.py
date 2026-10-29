from app.domain.ports.lecturas_repository import LecturasRepository


# Recursos permitidos y autorización de lectura; no depender de los filtros del navegador.
class ListarDatos:
    CLIENTE = {"productos", "carritos", "items", "pedidos", "detalles", "historial_pedidos", "pagos", "sesiones", "notificaciones", "franjas", "reembolsos"}
    PERSONAL = CLIENTE | {"movimientos", "eventos_pago", "informes"}

    def __init__(self, repositorio: LecturasRepository):
        self.repositorio = repositorio

    def ejecutar(self, recurso: str, registro: int, rol: str, limite=100, desplazamiento=0):
        if rol == "cliente":
            permitidos = self.CLIENTE
        elif rol == "trabajador":
            permitidos = self.PERSONAL
        elif rol == "administrador":
            permitidos = self.PERSONAL | {"usuarios"}
        else:
            permitidos = set()
        if recurso not in permitidos:
            raise PermissionError("No tienes permiso para consultar estos datos.")
        if not 1 <= limite <= 500 or desplazamiento < 0:
            raise ValueError("Paginación inválida")
        return self.repositorio.listar(recurso, registro, rol, limite, desplazamiento)
