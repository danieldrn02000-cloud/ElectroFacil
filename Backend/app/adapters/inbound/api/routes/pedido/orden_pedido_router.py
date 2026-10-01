from fastapi import APIRouter, Depends #APIRouter permite agrupar endpoints relacionados
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.pedido.orden_pedido_request import  OrdenPedidoRequest as Request  
from app.application.dto.schemas.pedido.orden_pedido_request_update import  OrdenPedidoRequestUpdate as RequestUpdate  
from app.adapters.outbound.repositories.pedido.postgres_orden_pedido_repository import(
    PostgresRepository) #repositorio
#casos de uso:
from app.application.use_cases.pedido.orden_pedido_UC.Crear import Crear #
from app.application.use_cases.pedido.orden_pedido_UC.Actualizar import Actualizar 


router= APIRouter(
    prefix="/orden_pedido",
    tags=["orden_pedido"]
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
    registro_usuario = request.registro_usuario,
    franja_id = request.franja_id,
    metodo_pago = request.metodo_pago,
    total = request.total,
    clave_idempotencia = request.clave_idempotencia,
    estado_pago = request.estado_pago
    )


@router.patch("/{id}")
def actualizar(
    id:int,
    request:RequestUpdate,
    db=Depends(get_db)
): 
    cambios = request.model_dump(exclude_unset=True) #completa los campos que no se envian en el request con los valores que ya tiene la entidad
    repositorio = PostgresRepository(db)
    caso_uso = Actualizar(repositorio)

    return caso_uso.ejecutar(
        id = id,
        cambios = cambios
    )

