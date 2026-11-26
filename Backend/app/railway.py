"""Entrada de producción: React y API bajo el mismo origen HTTPS de Railway."""
from contextlib import asynccontextmanager
import os
from pathlib import Path

from starlette.applications import Starlette
from starlette.exceptions import HTTPException
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.responses import JSONResponse

from app.main import app as api #se importa la api 

#staticFiles permite entregar archivos al navegador. Esta clase añade un comportamiento necesario para las páginas de React
class PaginasReact(StaticFiles):
    async def get_response(self, path, scope):
        try:
            #intenta servir el archivo indicado, si existe lo entrega
            return await super().get_response(path, scope)
        except HTTPException as error:
            # Una ruta de React admite recarga directa; archivos faltantes siguen siendo 404.
            if error.status_code != 404 or "." in Path(path).name or scope["method"] not in {"GET", "HEAD"}:
                raise
            #si falta parece una dirección react, entrega index
            return await super().get_response("index.html", scope)

#construye la app de producción. El argumento permite indicar una carpeta de front distina, algo que también resulta útil en las pruebas
def crear_app(directorio=None):
    #esta parte conserva el arranque y apagado que tiene el back
    @asynccontextmanager
    async def ciclo(app):
        # Los sockets y las agendas comparten exactamente el estado de la API montada.
        async with api.router.lifespan_context(api):
            yield
    #se define comprobación de salud, railway puede consultarlo para comprobar que el server responde.
    async def salud(request):
        return JSONResponse({"estado": "ok"})

    #Se obtiene la carpeta del front
    directorio = directorio or os.getenv("FRONTEND_DIST") or Path(__file__).resolve().parents[1] / "frontend-dist"
    #definición de rutas
    return Starlette(lifespan=ciclo, routes=[ #starletee es la biblioteca sobre la que también está construido FastAPI
        Route("/health", salud),
        Mount("/api", app=api),
        Mount("/", app=PaginasReact(directory=str(directorio), html=True, check_dir=False)),
    ])

#se crea la app que uvicorn ejecutará
app = crear_app()
