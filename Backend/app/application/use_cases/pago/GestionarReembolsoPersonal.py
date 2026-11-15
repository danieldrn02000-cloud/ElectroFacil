from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo
from app.domain.ports.pago.reembolso_personal_repository import ReembolsoPersonalRepository
from app.domain.policies.codigo_reembolso import validar_codigo_reembolso


# La identidad del revisor procede de la sesión; el rechazo requiere un motivo útil.
class GestionarReembolsoPersonal:
    def __init__(self, repo: ReembolsoPersonalRepository):
        self.repo = repo

    def decidir(self, actor, solicitud_id, decision, motivo=''):
        autorizar_gestion_catalogo(actor.rol)
        
        if decision not in {'aprobado', 'denegado'}:
            raise ValueError('Selecciona aprobar o denegar la solicitud.')
        motivo = motivo.strip()
        
        if len(motivo) > 2000 or (decision == 'denegado' and len(motivo) < 10):
            raise ValueError('Escribe un motivo de rechazo de entre 10 y 2000 caracteres.')
        
        return self.repo.decidir(actor, solicitud_id, decision, motivo)

    # El código identifica la autorización; solo el personal puede registrar el efectivo.
    def finalizar(self, actor, solicitud_id, codigo):
        autorizar_gestion_catalogo(actor.rol)
        return self.repo.finalizar(actor, solicitud_id, validar_codigo_reembolso(codigo))

    def agregar_categoria(self, actor, categoria_id):
        autorizar_gestion_catalogo(actor.rol)
        return self.repo.agregar_categoria(actor, categoria_id)

    def eliminar_categoria(self, actor, exclusion_id):
        autorizar_gestion_catalogo(actor.rol)
        return self.repo.eliminar_categoria(actor, exclusion_id)
