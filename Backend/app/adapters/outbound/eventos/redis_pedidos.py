import asyncio
import contextlib
import json
import logging
import os
from contextlib import asynccontextmanager
import redis
import redis.asyncio as redis_async
from app.infrastructure.database.database import SessionLocal
from app.infrastructure.database.models.pedido.avisos_pedido import AvisoPedidoModel

# Redis distribuye a todos los procesos; la bandeja persistente permite reintentar tras una caída.
#canal pub-sub:
CANAL='electrofacil:pedidos' #funciona como un tema al que pueden suscribirse varios procesos
#redis:// es el protocolo de conexion
def url_redis(): return os.getenv('REDIS_URL','redis://127.0.0.1:6379/0')
def cliente_async(): return redis_async.from_url(url_redis(),decode_responses=True,socket_connect_timeout=2)

#el programa utiliza dos clientes:
#redis.Redis cliente sincrono para publicar desde las operaciones manuales
#redis.asyncio: cliente asincrono para esperar mensajes dentro del websocket
def publicar_pendientes():

    cliente=redis.Redis.from_url(url_redis(),socket_connect_timeout=1,socket_timeout=1)
    try:
        with SessionLocal() as db:
            #consulta avisos_pedido buscando registros con publicado= false. Procesa hasta 100, ordenados por identificador
            eventos=db.query(AvisoPedidoModel).filter_by(publicado=False).order_by(AvisoPedidoModel.id).with_for_update(skip_locked=True).limit(100).all()

            #publicacion por parte sincrono
            for evento in eventos:
                #para cada aviso publica:
                cliente.publish(CANAL,json.dumps({'tipo':'nuevo','evento':evento.id}))
                evento.publicado=True #publicacion a redis completada
            #se guarda el movimiento en la base de datos
            db.commit()
    #se cierra la sesion
    finally: cliente.close() 


async def bucle_publicador():
    fallando=False

    while True:
        try:
            #Reintentar publicaciones después de una caida de redis
            await asyncio.to_thread(publicar_pendientes)
            fallando=False

        except Exception:
            if not fallando: logging.getLogger(__name__).warning('Avisos pendientes: revisa REDIS_URL y las migraciones. Se reintentará sin afectar los pedidos.')
    
            fallando=True
        await asyncio.sleep(1)

#Administrador del ciclo de vida del publicador
@asynccontextmanager
async def ciclo_avisos(app):
    #inicia la tarea
    tarea=asyncio.create_task(bucle_publicador())
    
    yield
    tarea.cancel() #cuando fastapi se apaga, la cancela
    with contextlib.suppress(asyncio.CancelledError): await tarea
