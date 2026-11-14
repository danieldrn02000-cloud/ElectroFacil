from app.domain.ports.pago.reembolso_cliente_repository import ReembolsoClienteRepository


# El cliente solicita una revisión; no autoriza ni ejecuta devoluciones de dinero.
class GestionarReembolsoCliente:
    def __init__(self, repo: ReembolsoClienteRepository):
        self.repo = repo

    def solicitar(self, actor, pedido_id, detalle_id, motivo, clave):
        if actor.rol != 'cliente':
            raise PermissionError('Solo el cliente propietario puede solicitar un reembolso.')
        
        motivo = motivo.strip()
        if not 10 <= len(motivo) <= 2000:
            raise ValueError('Escribe un motivo de entre 10 y 2000 caracteres.')
        return self.repo.solicitar(actor, pedido_id, detalle_id, motivo, clave)

    def cancelar(self, actor, solicitud_id):
        if actor.rol != 'cliente':
            raise PermissionError('Solo el cliente propietario puede cancelar su solicitud.')
        
        return self.repo.cancelar(actor, solicitud_id)
