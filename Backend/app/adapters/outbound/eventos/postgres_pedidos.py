from app.adapters.outbound.eventos.cancelaciones_checkout import ciclo_cancelaciones
from app.adapters.outbound.eventos.correos_pedidos import ciclo_correos
import asyncio
import contextlib
import json
import logging
import os

from datetime import datetime, timezone
from app.domain.policies.franja_revision import proxima_revision, ultima_revision
from app.domain.policies.horarios_recoleccion import ZONA
from contextlib import asynccontextmanager

import psycopg
from psycopg import sql
from sqlalchemy.engine import make_url
from app.infrastructure.database.database import engine, SessionLocal
from app.adapters.outbound.eventos.postgres_notificaciones import CANAL
from app.adapters.outbound.repositories.pedido.postgres_vencimiento_pedido_repository import PostgresVencimientoPedidoRepository
from app.application.use_cases.pedido.RevisarVencimientos import RevisarVencimientos

#Administra la conexion LISEN y las colas de los websockets conectados a ese procesos
class EscuchaPedidos:
    def __init__(self):
        self.suscriptores = set()
        self.conexion = None
        self.cancelaciones = asyncio.Event()
        self.lista = asyncio.Event()

    #crea un cola por conexión
    def suscribir(self):
        cola = asyncio.Queue(maxsize=32) #limite evita acumular mensajes indefinidamente si un navegaodr recibe cambios más lentemente de lo que se producen
        self.suscriptores.add(cola)
        return cola

    def retirar(self, cola): self.suscriptores.discard(cola)

    #coloca cada señal en las colas
    def distribuir(self, mensaje):
        if mensaje.get('recurso') == 'cancelaciones_checkout':
            self.cancelaciones.set()
            return
        if mensaje.get('tipo') == 'sincronizar':
            self.cancelaciones.set()
        for cola in tuple(self.suscriptores):

            #si alguna esta llena, descartas sus acumuladas y coloca tipo sincronizar
            if cola.full():
                while not cola.empty(): cola.get_nowait()
                cola.put_nowait({'tipo': 'sincronizar'})
            else: cola.put_nowait(mensaje)

    #mantiene una conexión dedicada
    async def ejecutar(self):
        espera = 1
        while True:
            try:
                # URL de SQLAlchemy convertida a DSN de psycopg, sin imprimir credenciales.
                url = make_url(os.environ['DATABASE_LISTEN_URL']) if os.getenv('DATABASE_LISTEN_URL') else engine.url
                dsn = url.set(drivername='postgresql').render_as_string(hide_password=False)
                
                async with await psycopg.AsyncConnection.connect(dsn,
                                                                autocommit=True, 
                                                                connect_timeout=5, 
                                                                application_name='electrofacil_listen_pedidos') as conexion:
                    self.conexion = conexion

                    #ejecuta LISTEN electrofacil_pedidos
                    await conexion.execute(sql.SQL('LISTEN {}').format(sql.Identifier(CANAL)))
                    self.lista.set()
                    self.distribuir({'tipo': 'sincronizar'})
                    espera = 1

                    #espera notificaciones
                    async for aviso in conexion.notifies():
                        try:
                            dato = json.loads(aviso.payload)

                            #si recibe un json valido de tipo nuevo o actualizado, distribuye a las colas locales
                            if isinstance(dato, dict) and dato.get('tipo') in {'nuevo','actualizado'}:
                                self.distribuir(dato)
                        except (ValueError, TypeError): pass
            except asyncio.CancelledError: raise
            except Exception:
                logging.getLogger(__name__).warning('Escucha de pedidos desconectada; se reintentará la conexión PostgreSQL.')
                self.distribuir({'tipo': 'sincronizar'})

                #intenta volver a conectarse con esperas crecientes hasta treinta segundos. 
                # Al restablcer la escucha envia sincronizar para recuperar cambios perdidos 
                await asyncio.sleep(espera)
                espera = min(espera * 2, 30)
            finally: self.conexion = None

# Recuperación inicial de la última franja y revisiones posteriores en límites de diez minutos.
def revisar_vencimientos(ahora=None):
    with SessionLocal() as db:

        while True:
            #construye el caso de uso con el instante de corte de la franja
            resultado = RevisarVencimientos(PostgresVencimientoPedidoRepository(db)).ejecutar(ahora)
            if resultado['errores']:
                logging.getLogger(__name__).error('Pedidos con reservas inconsistentes: %s', resultado['errores'])
            #procesa lotes de hasta 100 pedidos
            #continua mientras queden lotes completos y se está avanzanndo.
            if resultado['consultados'] < 100 or resultado['errores'] or not resultado['actualizados']: break

#determina cuando ejecutar esa revision
async def reloj_vencimientos(ahora=None, dormir=asyncio.sleep, revisar=None):
    reloj = ahora or (lambda: datetime.now(timezone.utc))
    operacion = revisar or revisar_vencimientos
    # Solo al iniciar: recuperar la última franja, usando su instante como corte.
    try: await asyncio.to_thread(operacion, ultima_revision(reloj()))
    except Exception: logging.getLogger(__name__).warning('No se pudo recuperar la franja anterior; se reintentará en la siguiente.')
    while True:
        inicio = reloj()
        destino = proxima_revision(inicio) #espera proxima revision

        #se duerme hasta que llegue la proxima revision
        await dormir(max(0, (destino - inicio).total_seconds()))
        
        #si cuando se llegue la hora:
        # Si el equipo se reanudó tarde, no ejecutar a las xx:03/xx:13: esperar otra franja.
        if reloj().astimezone(ZONA).minute % 10: continue
        try: await asyncio.to_thread(operacion, ultima_revision(reloj()))
        except Exception: logging.getLogger(__name__).warning('No se pudieron revisar vencimientos; se reintentará en la próxima franja.')

#inicia las dos tareas mediante el lifespan de fast api. escuchar notificaciones y esperar las franjas de revision
@asynccontextmanager
async def ciclo_avisos(app):
    app.state.avisos_pedidos = EscuchaPedidos()
    #inicia las dos tareas
    tareas = [asyncio.create_task(ciclo_cancelaciones(app.state.avisos_pedidos.cancelaciones, app.state.avisos_pedidos.lista)), asyncio.create_task(ciclo_correos()), asyncio.create_task(app.state.avisos_pedidos.ejecutar()), asyncio.create_task(reloj_vencimientos())]

    try: yield
    #al cerrar fastapi cancela ambas tareas
    finally:
        for tarea in tareas: tarea.cancel()
        for tarea in tareas:
            with contextlib.suppress(asyncio.CancelledError): await tarea
