from decimal import Decimal
from hashlib import sha256
import json

METODOS_MOSTRADOR = {"efectivo": "pago fisico con efectivo", "tarjeta": "pago fisico con tarjeta"}


# Revisión optimista para que confirmar una ventana antigua no venda otro contenido o precio.
def revision_carrito(carrito_id, items):
    datos = [[i['id'], i['producto_id'], i['cantidad'], str(i['producto']['precio']), i['producto']['nombre'],
              i['producto']['activo'], i['producto']['categoria_activa']] for i in sorted(items, key=lambda x: x['id'])]
    return sha256(json.dumps([carrito_id, datos], ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()


def total_carrito(items):
    return sum((Decimal(str(i['producto']['precio'])) * i['cantidad'] for i in items), Decimal('0.00')).quantize(Decimal('0.01'))


def validar_existencias(producto, cantidad):
    if not producto.activo or not producto.categoria_activa:
        raise ValueError("El producto o su categoría ya no está disponible.")
    
    if cantidad < 1 or cantidad > producto.stock_fisico - producto.stock_reservado:
        raise ValueError(f"Stock insuficiente para {producto.nombre}.")
