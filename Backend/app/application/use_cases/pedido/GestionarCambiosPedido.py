from app.domain.ports.pedido.cambios_pedido_repository import CambiosPedidoRepository

# Los cambios de recolección corresponden exclusivamente al cliente propietario.
class GestionarCambiosPedido:
    def __init__(self, repo: CambiosPedidoRepository): self.repo = repo

    def cancelar(self, actor, pedido_id):
        if actor.rol != 'cliente': raise PermissionError('Esta operación corresponde al cliente propietario.')
        return self.repo.cancelar(actor, pedido_id)

    def reprogramar(self, actor, pedido_id, fecha):
        if actor.rol != 'cliente': raise PermissionError('Esta operación corresponde al cliente propietario.')
        return self.repo.reprogramar(actor, pedido_id, fecha)
