"""Entrada de producción: React y API bajo el mismo origen HTTPS de Railway."""
from contextlib import asynccontextmanager
import os
from pathlib import Path

from starlette.applications import Starlette
from starlette.exceptions import HTTPException
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.responses import JSONResponse

from app.main import app as api


class PaginasReact(StaticFiles):
    async def get_response(self, path, scope):
        try:
            return await super().get_response(path, scope)
        except HTTPException as error:
            # Una ruta de React admite recarga directa; archivos faltantes siguen siendo 404.
            if error.status_code != 404 or "." in Path(path).name or scope["method"] not in {"GET", "HEAD"}:
                raise
            return await super().get_response("index.html", scope)


def crear_app(directorio=None):
    @asynccontextmanager
    async def ciclo(app):
        # Los sockets y las agendas comparten exactamente el estado de la API montada.
        async with api.router.lifespan_context(api):
            yield

    async def salud(request):
        return JSONResponse({"estado": "ok"})

    directorio = directorio or os.getenv("FRONTEND_DIST") or Path(__file__).resolve().parents[1] / "frontend-dist"
    return Starlette(lifespan=ciclo, routes=[
        Route("/health", salud),
        Mount("/api", app=api),
        Mount("/", app=PaginasReact(directory=str(directorio), html=True, check_dir=False)),
    ])


app = crear_app()
