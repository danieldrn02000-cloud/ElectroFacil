# Estado comercial independiente de la activación administrativa del catálogo.
def estado_disponibilidad(disponible, referencia):
    if disponible <= 0: return 'agotado'
    return 'escaso' if disponible < referencia else 'disponible'

class ProductosNoDisponibles(ValueError):
    def __init__(self, productos):
        self.productos = productos
        self.tono = 'peligro' if any(p['estado'] == 'agotado' for p in productos) else 'advertencia'
        
        nombres = ', '.join(f"{p['nombre']} ({p['estado']})" for p in productos)
        super().__init__(f'No se pueden agregar {nombres}: sus existencias son escasas o agotadas. Revisa tu carrito.')

#consulta disponibilidad para el carrito
def validar_para_carrito(producto, cliente=True):
    estado = estado_disponibilidad(producto.stock_fisico - producto.stock_reservado, producto.stock_referencia)
    
    if estado == 'agotado' or (cliente and estado == 'escaso'):
        raise ProductosNoDisponibles([{'id': producto.id, 'nombre': producto.nombre, 'estado': estado}])
