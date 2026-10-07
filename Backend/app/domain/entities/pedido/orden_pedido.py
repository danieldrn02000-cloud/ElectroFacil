
from datetime import datetime
from decimal import Decimal

class OrdenPedido:

    def __init__(
        self,
        registro_usuario: int,
        franja_id: int,
        metodo_pago: str,
        total: Decimal,
        clave_idempotencia: str,
        estado_pedido: str = "pendiente",
        estado_pago: str = "pendiente",
        creado_en: datetime | None = None, 
        listo_en: datetime | None = None,  #cuando se cumpla la franja y el trabajador lo habilite
        limite_retiro: datetime | None = None, 
        limite_prorroga: datetime | None = None, 
        entregado_en: datetime | None = None, 
        cancelado_en: datetime | None = None, 
        motivo_cancelacion: str | None = None, 
        id: int | None = None,
        token_recoleccion_hash : str|None = None,
        codigo_recoleccion_hash : str|None = None
    ) :
        self.registro_usuario = registro_usuario
        self.franja_id = franja_id
        self.metodo_pago = metodo_pago
        self.total = total
        self.clave_idempotencia = clave_idempotencia
        self.estado_pedido = estado_pedido
        self.estado_pago = estado_pago
        self.creado_en = creado_en
        self.listo_en = listo_en
        self.limite_retiro = limite_retiro
        self.limite_prorroga = limite_prorroga
        self.entregado_en = entregado_en
        self.cancelado_en = cancelado_en
        self.motivo_cancelacion = motivo_cancelacion
        self.id = id
        self.token_recoleccion_hash = token_recoleccion_hash
        self.codigo_recoleccion_hash = codigo_recoleccion_hash
