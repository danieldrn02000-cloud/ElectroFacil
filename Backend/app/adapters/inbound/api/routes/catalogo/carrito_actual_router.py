from fastapi import APIRouter, Depends, Response, HTTPException
from sqlalchemy.exc import IntegrityError
from app.domain.policies.disponibilidad_producto import ProductosNoDisponibles
from app.domain.policies.recoleccion_pedido import IntentosRecoleccionExcedidos
from app.adapters.inbound.api.dependencias.sesion import get_db_sesion, requerir_sesion
from app.adapters.outbound.repositories.catalogo.postgres_carrito_actual_repository import PostgresCarritoActualRepository
from app.application.use_cases.catalogo.carrito_actual_UC.GestionarCarrito import GestionarCarrito
from app.application.dto.schemas.catalogo.carrito_actual_request import AgregarCarritoRequest, CambiarCantidadRequest, VentaMostradorRequest


# Cada escritura obtiene propietario y rol de la cookie; nunca se aceptan precios o totales.
router = APIRouter(prefix='/mi-carrito', tags=['carrito y mostrador'])

#función que inicializa el caso de uso de carrito actual con la sesión de base de datos
def caso_carrito(db=Depends(get_db_sesion)):
    return GestionarCarrito(PostgresCarritoActualRepository(db))

#acceso y control de errores del caso de uso
def ejecutar(operacion):
    try: return operacion()
    except PermissionError as error: raise HTTPException(403, str(error)) from error
    except LookupError as error: raise HTTPException(404, str(error)) from error
    except ProductosNoDisponibles as error:
        raise HTTPException(409, {'mensaje': str(error), 'productos': error.productos, 'tono': error.tono}) from error
    except IntentosRecoleccionExcedidos: raise
    except ValueError as error: raise HTTPException(409, str(error)) from error
    except IntegrityError as error: raise HTTPException(409, 'El carrito o el inventario cambió. Recarga y vuelve a revisar.') from error


@router.get('')
def obtener(response: Response, actor=Depends(requerir_sesion), caso=Depends(caso_carrito)):
    response.headers['Cache-Control'] = 'no-store'
    return ejecutar(lambda: caso.obtener(actor))


@router.get('/horarios')
def horarios(response: Response, actor=Depends(requerir_sesion), caso=Depends(caso_carrito)):
    response.headers['Cache-Control'] = 'no-store'
    return caso.horarios()

#agregar productos al carrito
@router.post('/items')
def agregar(request: AgregarCarritoRequest, response: Response, actor=Depends(requerir_sesion), caso=Depends(caso_carrito)):
    response.headers['Cache-Control'] = 'no-store'
    return ejecutar(lambda: caso.agregar(actor, request.producto_id, request.cantidad))


@router.patch('/items/{item_id}')
def cambiar(item_id: int, request: CambiarCantidadRequest, response: Response, actor=Depends(requerir_sesion), caso=Depends(caso_carrito)):
    response.headers['Cache-Control'] = 'no-store'
    return ejecutar(lambda: caso.cambiar(actor, item_id, request.delta))


@router.delete('/items/{item_id}')
def quitar(item_id: int, response: Response, actor=Depends(requerir_sesion), caso=Depends(caso_carrito)):
    response.headers['Cache-Control'] = 'no-store'
    return ejecutar(lambda: caso.quitar(actor, item_id))


@router.post('/mostrador')
def mostrador(request: VentaMostradorRequest, response: Response, actor=Depends(requerir_sesion), caso=Depends(caso_carrito)):
    response.headers['Cache-Control'] = 'no-store'
    return ejecutar(lambda: caso.vender(actor, request.carrito_id, request.revision, request.metodo))
