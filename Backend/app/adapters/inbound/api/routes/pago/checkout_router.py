from app.domain.policies.error_checkout import ErrorCheckout
from app.adapters.outbound.pagos.diagnostico import fallo
from app.domain.policies.pago_checkout import firma_valida
from app.application.use_cases.pago.GestionarCheckout import GestionarCheckout
import os
import time
from fastapi import APIRouter, Depends, Request, HTTPException, Response
from app.adapters.inbound.api.dependencias.sesion import requerir_sesion,get_db_sesion
from app.application.dto.schemas.pedido.pedido_fisico_request import PedidoFisicoRequest
from app.adapters.outbound.pagos.postgres_checkout import PostgresCheckout
from app.adapters.outbound.pagos.mercado_pago import MercadoPago

router=APIRouter(prefix='/checkout',tags=['Checkout Pro'])

# Las rutas de consulta y creación siempre comprueban sesión y propiedad.
def ejecutar(db, funcion):
    try: return funcion()
    except LookupError as e: db.rollback();raise HTTPException(404,str(e))
    except PermissionError as e: db.rollback();raise HTTPException(403,str(e))
    except ValueError as e: db.rollback();raise HTTPException(409,str(e))
    except ErrorCheckout as e:
        db.rollback();raise HTTPException(503,{'mensaje':str(e),'diagnostico':e.diagnostico})
    except RuntimeError as e:
        db.rollback()
        error=fallo('CHECKOUT_CONFIGURATION','preparar_checkout','El pago en línea no está disponible por ahora. Inténtalo más tarde.',error=e)
        raise HTTPException(503,{'mensaje':str(error),'diagnostico':error.diagnostico})

@router.post('/iniciar')
def iniciar(datos:PedidoFisicoRequest,response:Response,actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):
    response.headers['Cache-Control']='no-store'
    return ejecutar(db,lambda:GestionarCheckout(PostgresCheckout(db)).iniciar(actor,datos))

@router.get('/{id}')
def consultar(id:str,response:Response,actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):
    response.headers['Cache-Control']='no-store'
    return ejecutar(db,lambda:GestionarCheckout(PostgresCheckout(db)).consultar(actor,id))

# La firma autentica la notificación; solo la consulta privada determina el estado financiero.
@router.post('/webhook')
def webhook(request:Request,db=Depends(get_db_sesion)):
    secreto=os.getenv('MP_WEBHOOK_SECRET','')
    if not secreto: raise HTTPException(503,'Webhook no configurado.')
    id=request.query_params.get('data.id','').lower()
    if not firma_valida(id,request.headers.get('x-request-id',''),request.headers.get('x-signature',''),secreto,time.time()):
        raise HTTPException(401,'Firma no válida.')
    return ejecutar(db,lambda:procesar(db,id))

def procesar(db,id):
    GestionarCheckout(PostgresCheckout(db)).confirmar(MercadoPago().pago(id))
    return {'recibido':True}

@router.post('/{id}/reintentar')
def reintentar(id:str,actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):
    def operacion():
        repo=PostgresCheckout(db)
        resultado=repo.consultar(actor,id)
        if resultado['pedido_id']: return resultado
        from app.infrastructure.database import models as m
        db.query(m.UsuarioModel).filter_by(registro=actor.registro).with_for_update().one()
        intento=db.query(m.IntentoCheckoutModel).filter_by(id=id,registro=actor.registro).with_for_update().one()
        pagos=repo.mp.pagos(id)
        intento.rechazo_ignorado=str(pagos[0]['id']) if pagos else None
        intento.estado='pendiente'; db.commit()
        return repo.publico(intento)
    return ejecutar(db,operacion)
