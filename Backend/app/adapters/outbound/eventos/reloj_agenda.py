"""Esperar una fecha o una señal sin conservar transacciones ni sondear agendas vacías."""
import asyncio
import logging
from datetime import datetime, timedelta, timezone


def utc(fecha):
    return fecha.replace(tzinfo=timezone.utc) if fecha.tzinfo is None else fecha.astimezone(timezone.utc)


async def ejecutar_agenda(procesar, cambios, lista):
    await lista.wait()
    while True:
        cambios.clear()  # Antes de leer: una señal durante la consulta no se pierde.
        try:
            siguiente = await asyncio.to_thread(procesar)
        except Exception:
            logging.getLogger(__name__).exception('No se pudo recuperar la agenda %s.', procesar.__name__)
            siguiente = datetime.now(timezone.utc) + timedelta(seconds=30)
        if cambios.is_set(): continue
        if siguiente is None:
            await cambios.wait()
        else:
            # Si otro proceso retiene filas vencidas, no girar continuamente sobre ellas.
            segundos = max(1, (utc(siguiente) - datetime.now(timezone.utc)).total_seconds())
            try: await asyncio.wait_for(cambios.wait(), timeout=segundos)
            except asyncio.TimeoutError: pass
