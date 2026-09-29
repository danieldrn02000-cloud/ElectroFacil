from fastapi import APIRouter, Depends #APIRouter permite agrupar endpoints relacionados
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.catalogo.categoria_request import CategoriaRequest #request 
from app.adapters.outbound.repositories.catalogo.postgres_categoria_repository import(
    PostgresCategoriaRepostory) #repositorio
#casos de uso:
from app.application.use_cases.catalogo.categoria_useCases.CrearCategoria import CrearCategoria
from app.application.use_cases.catalogo.categoria_useCases.Actualizar import Actualizar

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

@router.get("/{id}")
def obtener(
    id: int,
    db=Depends(get_db)
): 
    repositorio = PostgresCategoriaRepostory(db)
    return repositorio.obtener_por_id(id)


@router.post("/")
def crear_categoria(
    request: CategoriaRequest,
    db=Depends(get_db)
): 
    repositorio = PostgresCategoriaRepostory(db)
    caso_uso = CrearCategoria(repositorio)

    return caso_uso.ejecutar(
        nombre= request.nombre
    )


@router.put("/{id}")
def actualizar(
    id:int,
    request:CategoriaRequest,
    db=Depends(get_db)
): 
    repositorio = PostgresCategoriaRepostory(db)
    caso_uso = Actualizar(repositorio)

    return caso_uso.ejecutar(
        id=id,
        nombre= request.nombre
    )


@router.delete("/{id}")
def Eliminar(
    id: int,
    db = Depends(get_db)
):
    repositorio = PostgresCategoriaRepostory(db)
    return repositorio.eliminar(id)