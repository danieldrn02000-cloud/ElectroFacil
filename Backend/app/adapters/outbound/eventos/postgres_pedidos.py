from app.adapters.outbound.eventos.cancelaciones_checkout import ciclo_cancelaciones
from app.adapters.outbound.eventos.correos_pedidos import ciclo_correos
from app.adapters.outbound.eventos.senal_correos import registrar_destino
import asyncio
import contextlib
import json
import logging
import os

from datetime import datetime, timezone
from app.domain.policies.franja_revision import proxima_revision, ultima_revision
from app.domain.policies.horarios_recoleccion import ZONA
from app.adapters.outbound.eventos.reloj_agenda import ejecutar_agenda, utc
from app.infrastructure.database import models as m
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
        self.correos = asyncio.Event()
        self.vencimientos = asyncio.Event()
        self.recuperar_vencimientos = asyncio.Event()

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
        if mensaje.get('recurso') in {'agenda_correos', 'agenda_vencimientos'}:
            (self.correos if mensaje['recurso'] == 'agenda_correos' else self.vencimientos).set()
            return
        if mensaje.get('tipo') == 'sincronizar':
            self.cancelaciones.set()
            self.correos.set()
            self.vencimientos.set()
            self.recuperar_vencimientos.set()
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
                    #ejecuta LISTEN electrofacil_pedidos
                    await conexion.execute(sql.SQL('LISTEN {}').format(sql.Identifier(CANAL)))
                    self.conexion = conexion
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
                self.conexion = None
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

def procesar_agenda_vencimientos(ahora=None, recuperar=False):
    ahora = ahora or datetime.now(timezone.utc)
    # En una franja o al recuperar el servicio, usar su corte lógico, nunca adelantarlo.
    if recuperar or ahora.astimezone(ZONA).minute % 10 == 0:
        revisar_vencimientos(ultima_revision(ahora))
    with SessionLocal() as db:
        fila = db.query(m.OrdenPedidoModel.proximo_vencimiento_en).filter(
            m.OrdenPedidoModel.proximo_vencimiento_en.is_not(None)).order_by(m.OrdenPedidoModel.proximo_vencimiento_en).first()
        if not fila: return None
        siguiente = utc(fila[0])
        return proxima_revision(ahora) if siguiente <= ahora else siguiente


async def reloj_vencimientos(cambios, lista, recuperar):
    recuperar.set()
    def procesar():
        inicial = recuperar.is_set()
        recuperar.clear()
        try: return procesar_agenda_vencimientos(recuperar=inicial)
        except Exception:
            if inicial: recuperar.set()
            raise
    await ejecutar_agenda(procesar, cambios, lista)

# Una escucha compartida despierta las agendas; ninguna depende de navegadores conectados.
@asynccontextmanager
async def ciclo_avisos(app):
    escucha = app.state.avisos_pedidos = EscuchaPedidos()
    retirar_correos = registrar_destino(escucha.correos)
    # Recuperar el outbox aunque LISTEN no haya conectado. Los commits locales despiertan
    # esta agenda; LISTEN conserva la sincronización entre procesos y tras reconectar.
    lista_correos = asyncio.Event()
    lista_correos.set()
    tareas = [
        asyncio.create_task(ciclo_cancelaciones(escucha.cancelaciones, escucha.lista)),
        asyncio.create_task(ciclo_correos(escucha.correos, lista_correos)),
        asyncio.create_task(escucha.ejecutar()),
        asyncio.create_task(reloj_vencimientos(escucha.vencimientos, escucha.lista, escucha.recuperar_vencimientos)),
    ]

    try: yield
    # Al cerrar FastAPI, cancelar las esperas y la escucha.
    finally:
        retirar_correos()
        for tarea in tareas: tarea.cancel()
        for tarea in tareas:
            with contextlib.suppress(asyncio.CancelledError): await tarea
