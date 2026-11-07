from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.responses import JSONResponse

# Los errores de confirmación no deben devolver el cuerpo con las contraseñas recibidas.
async def error_validacion(request, error):
    if request.url.path in {'/cuenta/password', '/cuenta/recuperacion/restablecer'}:
        return JSONResponse(status_code=422, content={'detail': [
            {'loc': e['loc'], 'msg': e['msg'], 'type': e['type']} for e in error.errors()]})
    return await request_validation_exception_handler(request, error)
