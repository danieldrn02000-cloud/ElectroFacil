from fastapi import FastAPI
from sqlalchemy import text
from app.adapters.inbound.api.routes.producto_router import (router as producto_router)
from app.infrastructure.database.database import engine
from app.adapters.inbound.api.routes.categoria_router import (router as categoria_router)
from app.adapters.inbound.api.routes.usuario_router import (router as usuario_router)

app = FastAPI(
    title="ElectroFacil API",
    description="API REST del sistema electroFacil",
    version="0.1.0"
)

@app.get("/db-test")
def database_test():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        return {"database":result.scalar()}

app.include_router(categoria_router)
app.include_router(producto_router)
app.include_router(usuario_router)