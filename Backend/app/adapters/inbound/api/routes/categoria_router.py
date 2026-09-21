from fastapi import APIRouter, Depends #APIRouter permite agrupar endpoints relacionados
from app.infrastructure.database.database import SessionLocal

from app.adapters.outbound.persistence.repositories.postgres_categoria_repository import(
    PostgresCategoriaRepostory
)

router= APIRouter(
    prefix="/categorias",
    tags=["Categorias"]
)

#Inicar sesion de la base de datos
def get_db():
    db=SessionLocal()

    try:
        yield db
    finally:
        db.close()


#endpoint GET/categorias
@router.get("/")
def obtener_categorias(
    db=Depends(get_db)
): 
    repositorio = PostgresCategoriaRepostory(db)
    return repositorio.obtener_todos()