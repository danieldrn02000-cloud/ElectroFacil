from fastapi import HTTPException, Request


# Evitar escrituras CRUD aisladas que omitan propiedad, precios, inventario o la confirmación.
def solo_lectura_legacy(request: Request):
    if request.method not in {'GET', 'HEAD', 'OPTIONS'}:
        raise HTTPException(409, 'Usa /mi-carrito para modificar el carrito y confirmar ventas de mostrador.')
