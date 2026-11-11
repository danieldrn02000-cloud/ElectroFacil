from app.domain.ports.pedido.flujo_pedido_repository import FlujoPedidoRepository
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo

# El cliente crea; únicamente personal prepara y entrega. Sin transiciones automáticas.
class GestionarPedidoFisico:
    def __init__(self, repo: FlujoPedidoRepository): self.repo = repo
    
    def crear(self, actor, carrito_id, revision, fecha):
        if actor.rol != 'cliente': raise PermissionError('Esta operación corresponde al carrito del cliente.')
        return self.repo.crear(actor, carrito_id, revision, fecha)
    
    def preparar(self, actor, pedido_id, detalle_id=None):
        autorizar_gestion_catalogo(actor.rol)
        return self.repo.preparar(actor, pedido_id, detalle_id)
    
    def entregar(self, actor, pedido_id, metodo, identificacion, credencial):
        autorizar_gestion_catalogo(actor.rol)
        if metodo not in {'efectivo','tarjeta','mercadopago'}: raise ValueError('Selecciona efectivo o tarjeta.')
        if identificacion not in {'qr', 'codigo', 'password'}: raise ValueError('Selecciona cómo identificar al cliente.')
        return self.repo.entregar(actor, pedido_id, metodo, identificacion, credencial)

    def recoleccion(self, actor, pedido_id):
        if actor.rol != 'cliente': raise PermissionError('Solo el cliente propietario puede consultar sus códigos.')
        return self.repo.recoleccion(actor, pedido_id)
