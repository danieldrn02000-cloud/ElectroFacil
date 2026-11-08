from fastapi.exception_handlers import request_validation_exception_handler #manejador predeterminado de FastAPI para errores de validación
from fastapi.responses import JSONResponse #permite construir una respuesta HTTP con contenido JSon y codigo de estado

#Personalización de las respuestas de errores de validación de FastAPI para evitar que se devuelvan constraseñas recibidas en dos rutas concretas
async def error_validacion(request, error):
    #revisa que la peticion corresponda a las siguientes rutas:
    if request.url.path in {'/cuenta/password', '/cuenta/recuperacion/restablecer'} or (
        request.url.path.startswith('/pedidos-flujo/') and request.url.path.endswith('/entregar')):
        # devuelve donde ocurrio el error (loc), la explicacion del problema (msg) y el identificacdor del tipo de error (type)
        return JSONResponse(status_code=422, content={'detail': [
            {'loc': e['loc'], 'msg': e['msg'], 'type': e['type']} for e in error.errors()]})
    
    return await request_validation_exception_handler(request, error)
