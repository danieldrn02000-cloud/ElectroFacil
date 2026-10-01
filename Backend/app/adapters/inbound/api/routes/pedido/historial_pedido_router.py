from fastapi import APIRouter, Depends #APIRouter permite agrupar endpoints relacionados
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.pedido.historial_pedido_request import  HistorialPedidoRequest as Request  
from app.adapters.outbound.repositories.pedido.postgres_historial_pedido_repository import(
    PostgresRepository) #repositorio
#casos de uso:
from app.application.use_cases.pedido.historial_pedido_UC.Crear import Crear 


router= APIRouter(
    prefix="/historial_pedido",
    tags=["historial_pedido"]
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

    return caso_uso.ejecutar(
        orden_pedido_id = request.orden_pedido_id,
        tipo_evento = request.tipo_evento,
        clave_evento = request.clave_evento,
        usuario_id = request.usuario_id
    )


@router.delete("/{id}")
def eliminar(
    id:int,
    db=Depends(get_db)
): 
    repositorio = PostgresRepository(db)
    return repositorio.eliminar(id)

