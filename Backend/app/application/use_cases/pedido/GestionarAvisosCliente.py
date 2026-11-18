from app.domain.ports.pedido.avisos_pedido_repository import AvisosPedidoRepository

# El cliente reconoce únicamente sus propios avisos de preparación y cancelación.
class GestionarAvisosCliente:
    def __init__(self, repo: AvisosPedidoRepository): self.repo = repo
    
    def _autorizar(self, actor):
        if actor.rol != 'cliente': raise PermissionError('Esta operación corresponde a clientes.')
   
    def estado(self, actor):
        self._autorizar(actor)
        return self.repo.estado(actor.registro)
    
    def reconocer(self, actor, hasta):
        self._autorizar(actor)
        return self.repo.reconocer(actor.registro, hasta)
