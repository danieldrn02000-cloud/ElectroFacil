from fastapi import HTTPException, Request


# El CRUD anterior no verifica las reglas de solicitudes ni puede decidir por el personal.
def solo_lectura_reembolsos_legacy(request: Request):
    if request.method not in {'GET', 'HEAD', 'OPTIONS'}:
        raise HTTPException(409, 'El módulo anterior de reembolsos es de solo lectura. Usa /mis-reembolsos para las solicitudes del cliente.')
