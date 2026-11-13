from app.domain.ports.pago.checkout_repository import CheckoutRepository

# La identidad procede de la sesión; el formulario nunca decide a qué cliente cobrar.
class GestionarCheckout:
    def __init__(self, repo: CheckoutRepository): self.repo=repo
    
    def iniciar(self, actor, solicitud):
        if actor.rol != 'cliente': raise PermissionError('Se requiere una cuenta de cliente.')
        return self.repo.iniciar(actor,solicitud)
    
    def consultar(self, actor, id, revisar=False):
        return self.repo.consultar(actor,id,revisar=revisar)
    
    def confirmar(self, pago): 
        return self.repo.confirmar(pago)

    def cancelar(self, actor, id):
        if actor.rol != 'cliente': raise PermissionError('Se requiere una cuenta de cliente.')
        return self.repo.cancelar(actor,id)

    def abandonar(self, actor, id):
        if actor.rol != 'cliente': raise PermissionError('Se requiere una cuenta de cliente.')
        return self.repo.abandonar(actor,id)
