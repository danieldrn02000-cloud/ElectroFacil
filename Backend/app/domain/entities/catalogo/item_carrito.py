class ItemCarrito:
    def __init__(
            self,
            carrito_id : int,
            producto_id : int,
            cantidad: int,
            activo: bool,
            id: int |None = None
            ):
        self.id = id
        self.carrito_id = carrito_id
        self.producto_id= producto_id
        self.cantidad = cantidad
        self.activo = activo
        