from fastapi import APIRouter, Depends #APIRouter permite agrupar endpoints relacionados
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.catalogo.item_carrito_request import  Request #request 
from app.application.dto.schemas.catalogo.item_carrito_request_update import  RequestUpdate #request 
from app.adapters.outbound.repositories.catalogo.postgres_item_carrito_repository import(
    PostgresRepository) #repositorio
#casos de uso:
from app.application.use_cases.catalogo.item_carrito_useCases.Crear import Crear
from app.application.use_cases.catalogo.item_carrito_useCases.Actualizar import Actualizar

router= APIRouter(
    prefix="/itemCarrito",
    tags=["ItemCarrito"]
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
def obtener_todo(
    db=Depends(get_db)
): 
    repositorio = PostgresRepository(db)
    return repositorio.obtener_todos()

@router.get("/{id}")
def obtener(
    id: int,
    db=Depends(get_db)
): 
    repositorio = PostgresRepository(db)
    return repositorio.obtener_por_id(id)


@router.post("/")
def crear_categoria(
    request: Request,
    db=Depends(get_db)
): 
    repositorio = PostgresRepository(db)
    caso_uso = Crear(repositorio)

    return caso_uso.ejecutar(
        carrito_id = request.carrito_id,
        producto_id = request.producto_id,
        cantidad= request.cantidad
    )


@router.put("/{id}")
def actualizar(
    id:int,
    request:RequestUpdate,
    db=Depends(get_db)
): 
    repositorio = PostgresRepository(db)
    caso_uso = Actualizar(repositorio, id)

    return caso_uso.ejecutar(
        cantidad= request.cantidad
    )


@router.delete("/{id}")
def Eliminar(
    id: int,
    db = Depends(get_db)
):
    repositorio = PostgresRepository(db)
    return repositorio.eliminar(id)