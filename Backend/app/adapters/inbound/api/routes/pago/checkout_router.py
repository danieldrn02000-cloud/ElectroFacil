from app.domain.policies.pago_checkout import DiscrepanciaPago
from app.adapters.outbound.pagos.diagnostico import discrepancia
from app.domain.policies.error_checkout import ErrorCheckout #para diagnostico de erroes
from app.adapters.outbound.pagos.diagnostico import fallo #diag fallos

from app.domain.policies.pago_checkout import firma_valida
from app.application.use_cases.pago.GestionarCheckout import GestionarCheckout
import os
import time
from fastapi import APIRouter, Depends, Request, HTTPException, Response
from app.adapters.inbound.api.dependencias.sesion import requerir_sesion,get_db_sesion
from app.application.dto.schemas.pedido.pedido_fisico_request import CheckoutCarritoRequest
from app.adapters.outbound.pagos.postgres_checkout import PostgresCheckout
from app.adapters.outbound.pagos.mercado_pago import MercadoPago

router=APIRouter(prefix='/checkout',tags=['Checkout Pro'])

#inicializacion de caso de uso y cacheo de erroes
#Las rutas de consulta y creación siempre comprueban sesión y propiedad.
# se tienen cuatro opciones: inciciar, obtener, webhook y reintentar
def ejecutar(db, funcion):
    try: return funcion()

    except LookupError as e: db.rollback();raise HTTPException(404,str(e))
    except PermissionError as e: db.rollback();raise HTTPException(403,str(e))
    except DiscrepanciaPago as e:
        db.rollback();error=discrepancia(e)
        raise HTTPException(error.http_status,{'mensaje':str(error),'diagnostico':error.diagnostico})
    except ValueError as e: db.rollback();raise HTTPException(409,str(e))
    except ErrorCheckout as e:
        db.rollback();raise HTTPException(e.http_status,{'mensaje':str(e),'diagnostico':e.diagnostico})
    except RuntimeError as e:
        db.rollback()
        error=fallo('CHECKOUT_CONFIGURATION','preparar_checkout','El pago en línea no está disponible por ahora. Inténtalo más tarde.',error=e)
        raise HTTPException(error.http_status,{'mensaje':str(error),'diagnostico':error.diagnostico})

@router.post('/iniciar')
#recibe request, ve que la sesión sea valida
def iniciar(datos:CheckoutCarritoRequest,response:Response,actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):
    response.headers['Cache-Control']='no-store'
    #delega tarea al caso de Gestionar Checkout.iniciar. Envia actor y datos
    return ejecutar(db,lambda:GestionarCheckout(PostgresCheckout(db)).iniciar(actor,datos))

@router.get('/{id}')
#busca por id
def consultar(id:str,response:Response,revisar:bool=False,actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):
    response.headers['Cache-Control']='no-store'
    #envia actor e id
    return ejecutar(db,lambda:GestionarCheckout(PostgresCheckout(db)).consultar(actor,id,revisar=revisar))

@router.post('/pedido/{pedido_id}/iniciar')
def iniciar_pago_pedido(pedido_id:int,response:Response,actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):
    response.headers['Cache-Control']='no-store'
    return ejecutar(db,lambda:PostgresCheckout(db).iniciar_pedido(actor,pedido_id))

@router.get('/pedido/{pedido_id}/actual')
def pago_actual_pedido(pedido_id:int,response:Response,actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):
    response.headers['Cache-Control']='no-store'
    def operacion():
        from app.infrastructure.database import models as m
        if actor.rol != 'cliente': raise PermissionError('Se requiere una cuenta de cliente.')
        pedido=db.query(m.OrdenPedidoModel).filter_by(id=pedido_id,registro_usuario=actor.registro).one_or_none()
        if not pedido: raise LookupError('Pedido no encontrado.')
        intento=db.query(m.IntentoCheckoutModel).filter_by(pedido_objetivo_id=pedido_id,pedido_id=None).filter(m.IntentoCheckoutModel.estado!='cancelado').one_or_none()
        return PostgresCheckout(db).publico(intento) if intento else None
    return ejecutar(db,operacion)

@router.post('/{id}/mostrador')
def cambiar_a_mostrador(id:str,response:Response,actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):
    response.headers['Cache-Control']='no-store'
    return ejecutar(db,lambda:PostgresCheckout(db).cambiar_a_mostrador(actor,id))

#para la comunicación con el webhook
# La firma autentica la notificación; solo la consulta privada determina el estado financiero.
@router.post('/webhook')
def webhook(request:Request,db=Depends(get_db_sesion)):
    #obtiene token de webhook
    secreto=os.getenv('MP_WEBHOOK_SECRET','') 
    if not secreto: raise HTTPException(503,'Webhook no configurado.')
    
    #obtiene id de la request 
    id=request.query_params.get('data.id','').lower()
    if not firma_valida(id,request.headers.get('x-request-id',''),request.headers.get('x-signature',''),secreto,time.time()):
        raise HTTPException(401,'Firma no válida.')
    #despues nos vamos a procesar
    return ejecutar(db,lambda:procesar(db,id))

def procesar(db,id):
    #nos vamos a confirmar enviando el id del pago de la clase MercadoPago
    GestionarCheckout(PostgresCheckout(db)).confirmar(MercadoPago().pago(id))
    return {'recibido':True}

@router.post('/{id}/reintentar')
#reintenta según id
def reintentar(id:str,actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):

    def operacion():
        #obtiene repositorio del checkout y consulta pedido, si obtiene el resultado esperado retorna
        repo=PostgresCheckout(db)
        resultado=repo.consultar(actor,id)
        if resultado['pedido_id']: return resultado

        from app.infrastructure.database import models as m
        db.query(m.UsuarioModel).filter_by(registro=actor.registro).with_for_update().one()
        intento=db.query(m.IntentoCheckoutModel).filter_by(id=id,registro=actor.registro).with_for_update().one()
        
        if intento.pedido_id: return repo.publico(intento)
        if intento.estado in {'cancelando','cancelado','revision'}: raise ValueError('Este intento no permite reintentar el pago.')
        pagos=repo.mp.pagos(id)
        
        intento.rechazo_ignorado=str(pagos[0]['id']) if pagos else None
        intento.estado='pendiente'; 
        db.commit()
        return repo.publico(intento)
    return ejecutar(db,operacion)


@router.post('/{id}/cancelar')
def cancelar(id:str,response:Response,actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):
    response.headers['Cache-Control']='no-store'
    return ejecutar(db,lambda:GestionarCheckout(PostgresCheckout(db)).cancelar(actor,id))


@router.post('/{id}/abandonar')
def abandonar(id:str,response:Response,actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):
    response.headers['Cache-Control']='no-store'
    def operacion():
        repo=PostgresCheckout(db)
        resultado=GestionarCheckout(repo).abandonar(actor,id)
        
        if resultado['estado']=='cancelado': resultado['carrito']=repo.carritos.obtener(actor)
        return resultado
    return ejecutar(db,operacion)
