import asyncio
import contextlib
import json
import logging
import os
from datetime import datetime, timezone
from app.domain.policies.franja_revision import proxima_revision
from app.domain.policies.horarios_recoleccion import ZONA
from contextlib import asynccontextmanager
import psycopg
from psycopg import sql
from sqlalchemy.engine import make_url
from app.infrastructure.database.database import engine, SessionLocal
from app.adapters.outbound.eventos.postgres_notificaciones import CANAL
from app.adapters.outbound.repositories.pedido.postgres_vencimiento_pedido_repository import PostgresVencimientoPedidoRepository
from app.application.use_cases.pedido.RevisarVencimientos import RevisarVencimientos

# Una conexión LISTEN dedicada por proceso y colas acotadas para sus WebSockets.
class EscuchaPedidos:
    def __init__(self):
        self.suscriptores = set()
        self.conexion = None

    def suscribir(self):
        cola = asyncio.Queue(maxsize=32)
        self.suscriptores.add(cola)
        return cola

    def retirar(self, cola): self.suscriptores.discard(cola)

    def distribuir(self, mensaje):
        for cola in tuple(self.suscriptores):
            if cola.full():
                while not cola.empty(): cola.get_nowait()
                cola.put_nowait({'tipo': 'sincronizar'})
            else: cola.put_nowait(mensaje)

    async def ejecutar(self):
        espera = 1
        while True:
            try:
                # URL de SQLAlchemy convertida a DSN de psycopg, sin imprimir credenciales.
                url = make_url(os.environ['DATABASE_LISTEN_URL']) if os.getenv('DATABASE_LISTEN_URL') else engine.url
                dsn = url.set(drivername='postgresql').render_as_string(hide_password=False)
                async with await psycopg.AsyncConnection.connect(dsn, autocommit=True, connect_timeout=5, application_name='electrofacil_listen_pedidos') as conexion:
                    self.conexion = conexion
                    await conexion.execute(sql.SQL('LISTEN {}').format(sql.Identifier(CANAL)))
                    self.distribuir({'tipo': 'sincronizar'})
                    espera = 1
                    async for aviso in conexion.notifies():
                        try:
                            dato = json.loads(aviso.payload)
                            if isinstance(dato, dict) and dato.get('tipo') in {'nuevo','actualizado'}:
                                self.distribuir(dato)
                        except (ValueError, TypeError): pass
            except asyncio.CancelledError: raise
            except Exception:
                logging.getLogger(__name__).warning('Escucha de pedidos desconectada; se reintentará la conexión PostgreSQL.')
                self.distribuir({'tipo': 'sincronizar'})
                await asyncio.sleep(espera)
                espera = min(espera * 2, 30)
            finally: self.conexion = None

# La revisión se ejecuta exclusivamente al llegar al siguiente límite de diez minutos.
def revisar_vencimientos():
    with SessionLocal() as db:
        while True:
            resultado = RevisarVencimientos(PostgresVencimientoPedidoRepository(db)).ejecutar()
            if resultado['errores']:
                logging.getLogger(__name__).error('Pedidos con reservas inconsistentes: %s', resultado['errores'])
            if resultado['consultados'] < 100 or resultado['errores'] or not resultado['actualizados']: break

async def reloj_vencimientos(ahora=None, dormir=asyncio.sleep, revisar=None):
    reloj = ahora or (lambda: datetime.now(timezone.utc))
    operacion = revisar or revisar_vencimientos
    while True:
        inicio = reloj()
        destino = proxima_revision(inicio)
        await dormir(max(0, (destino - inicio).total_seconds()))
        # Si el equipo se reanudó tarde, no ejecutar a las xx:03/xx:13: esperar otra franja.
        if reloj().astimezone(ZONA).minute % 10: continue
        try: await asyncio.to_thread(operacion)
        except Exception: logging.getLogger(__name__).warning('No se pudieron revisar vencimientos; se reintentará en la próxima franja.')

@asynccontextmanager
async def ciclo_avisos(app):
    app.state.avisos_pedidos = EscuchaPedidos()
    tareas = [asyncio.create_task(app.state.avisos_pedidos.ejecutar()), asyncio.create_task(reloj_vencimientos())]
    try: yield
    finally:
        for tarea in tareas: tarea.cancel()
        for tarea in tareas:
            with contextlib.suppress(asyncio.CancelledError): await tarea
