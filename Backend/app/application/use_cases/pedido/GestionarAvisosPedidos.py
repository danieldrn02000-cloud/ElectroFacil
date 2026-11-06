from app.domain.ports.pedido.avisos_pedido_repository import AvisosPedidoRepository
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo

# El reconocimiento siempre corresponde a la identidad autenticada.
class GestionarAvisosPedidos:
    def __init__(self, repo: AvisosPedidoRepository): self.repo = repo
    
    def estado(self, actor):
        autorizar_gestion_catalogo(actor.rol)
        return self.repo.estado(actor.registro)
    
    def reconocer(self, actor, hasta):
        autorizar_gestion_catalogo(actor.rol)
        return self.repo.reconocer(actor.registro, hasta)
