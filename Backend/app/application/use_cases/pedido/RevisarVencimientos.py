from datetime import datetime, timezone
from app.domain.ports.pedido.vencimiento_pedido_repository import VencimientoPedidoRepository

# El reloj puede inyectarse para comprobar los límites sin esperar horas reales.
class RevisarVencimientos:
    def __init__(self, repo: VencimientoPedidoRepository): self.repo = repo

    def ejecutar(self, ahora=None):
        ahora = ahora or datetime.now(timezone.utc)
        
        if ahora.tzinfo is None: raise ValueError('El reloj debe incluir zona horaria.')
        return self.repo.procesar(ahora)
