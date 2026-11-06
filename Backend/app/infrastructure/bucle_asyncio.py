import asyncio

# psycopg asíncrono necesita SelectorEventLoop también al ejecutar Uvicorn en Windows sin reload.
def crear_bucle():
    return asyncio.SelectorEventLoop()
