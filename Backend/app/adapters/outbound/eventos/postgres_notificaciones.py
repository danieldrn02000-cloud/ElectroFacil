import json
from sqlalchemy import text

# La señal se entrega solamente cuando confirma la transacción que cambia el pedido.
CANAL = 'electrofacil_pedidos'

def notificar_pedidos(db, tipo='actualizado', evento=None, registro=None):
    datos = {'tipo': tipo}
    
    if registro is not None: datos['registro'] = registro
    if evento is not None:
        datos['evento'] = evento
    db.execute(text('SELECT pg_notify(:canal, :mensaje)'), {'canal': CANAL, 'mensaje': json.dumps(datos)})
