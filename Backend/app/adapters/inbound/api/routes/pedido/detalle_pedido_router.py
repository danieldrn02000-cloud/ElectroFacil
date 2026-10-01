from fastapi import APIRouter, Depends #APIRouter permite agrupar endpoints relacionados
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.pedido.detalle_pedido_request import  DetallePedidoRequest as Request  
from app.adapters.outbound.repositories.pedido.postgres_detalle_pedido_repository import(
    PostgresRepository) #repositorio
#casos de uso:
from app.application.use_cases.pedido.detalle_pedido_UC.Crear import Crear 


router= APIRouter(
    prefix="/detalle_pedido",
    tags=["detalle_pedido"]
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
        producto_id = request.producto_id,
        cantidad = request.cantidad,
        precio_unitario = request.precio_unitario,
        nombre_producto = request.nombre_producto
    )


@router.delete("/{id}")
def eliminar(
    id:int,
    db=Depends(get_db)
): 
    repositorio = PostgresRepository(db)
    return repositorio.eliminar(id)

