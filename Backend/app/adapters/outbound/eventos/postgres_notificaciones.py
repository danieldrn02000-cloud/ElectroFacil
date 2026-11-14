import json
from sqlalchemy import text

# La señal se entrega solamente cuando confirma la transacción que cambia el pedido.
CANAL = 'electrofacil_pedidos'

def notificar_pedidos(db, tipo='actualizado', evento=None, registro=None, recurso=None):
    datos = {'tipo': tipo}
    if recurso is not None: datos['recurso'] = recurso
    
    if registro is not None: datos['registro'] = registro
    if evento is not None:
        datos['evento'] = evento
    db.execute(text('SELECT pg_notify(:canal, :mensaje)'), {'canal': CANAL, 'mensaje': json.dumps(datos)})

# Aviso durable + señal transaccional; el mismo bloqueo ordena todos los tipos por commit.
def registrar_aviso_pedido(db, pedido, tipo):
    from app.infrastructure.database.models.pedido.avisos_pedido import AvisoPedidoModel
    db.execute(text('SELECT pg_advisory_xact_lock(-994810)'))
    aviso = AvisoPedidoModel(pedido_id=pedido.id, tipo=tipo)
    db.add(aviso)
    db.flush()
    notificar_pedidos(db, 'nuevo' if tipo == 'nuevo' else 'actualizado', aviso.id, pedido.registro_usuario)
