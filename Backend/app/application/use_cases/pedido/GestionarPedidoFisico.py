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
    
    def entregar(self, actor, pedido_id, metodo):
        autorizar_gestion_catalogo(actor.rol)
        if metodo not in {'efectivo','tarjeta'}: raise ValueError('Selecciona efectivo o tarjeta.')
        return self.repo.entregar(actor, pedido_id, metodo)
