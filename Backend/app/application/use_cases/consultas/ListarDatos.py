from app.domain.ports.lecturas_repository import LecturasRepository

# Recursos permitidos y autorización de lectura; no depender de los filtros del navegador.
class ListarDatos:
    CLIENTE = {"categorias_sin_garantia","productos", "carritos", "items", "pedidos", "detalles",  "franjas","historial_pedidos", "pagos", "pagos_fisicos", "reembolsos","sesiones"}
    PERSONAL = CLIENTE | {"notificaciones","movimientos", "eventos_pago", "informes"}

    def __init__(self, repositorio: LecturasRepository):
        self.repositorio = repositorio

    def ejecutar(self, recurso: str, registro: int, rol: str, limite=100, desplazamiento=0):
        #obtiene permisos
        if rol == "cliente":
            permitidos = self.CLIENTE
            
        elif rol == "trabajador":
            permitidos = self.PERSONAL

        elif rol == "administrador":
            permitidos = self.PERSONAL | {"usuarios"}
        else:
            permitidos = set()

        #si no esta autorizado: error
        if recurso not in permitidos:
            raise PermissionError("No tienes permiso para consultar estos datos.")
        
        if not 1 <= limite <= 500 or desplazamiento < 0:
            raise ValueError("Paginación inválida")
        
        return self.repositorio.listar(recurso, registro, rol, limite, desplazamiento)
