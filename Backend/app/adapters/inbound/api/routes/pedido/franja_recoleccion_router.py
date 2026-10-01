from fastapi import APIRouter, Depends #APIRouter permite agrupar endpoints relacionados
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.pedido.franja_recoleccion_request import (FranjaRecoleccionRequest as Request, unir_fecha)
from app.application.dto.schemas.pedido.franja_recoleccion_request_update import  FranjaRecoleccionRequestUpdate  as RequestUpdate
from app.adapters.outbound.repositories.pedido.postgres_franja_recoleccion_repository import(
    PostgresRepository) #repositorio
#casos de uso:
from app.application.use_cases.pedido.franja_recoleccion_UC.Crear import Crear 
from app.application.use_cases.pedido.franja_recoleccion_UC.Actualizar import Actualizar 


router= APIRouter(
    prefix="/franja_recoleccion",
    tags=["franja_recoleccion"]
)

#Inicar sesion de la base de datos
def get_db():
    db=SessionLocal()

    try:
        yield db
    finally:
        db.close()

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
def crear(
    request: Request,
    db=Depends(get_db)
): 
    repositorio = PostgresRepository(db)
    caso_uso = Crear(repositorio)

    fecha_completa = unir_fecha(request)
    return caso_uso.ejecutar(
        fecha_inicio = fecha_completa
    )


@router.patch("/{id}")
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