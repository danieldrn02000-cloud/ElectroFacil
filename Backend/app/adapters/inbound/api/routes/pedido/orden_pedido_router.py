from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from app.infrastructure.database.database import SessionLocal
from app.adapters.outbound.repositories.pedido.postgres_orden_pedido_repository import PostgresRepository
from app.application.dto.schemas.pedido.orden_pedido_request import OrdenPedidoRequest
from app.application.dto.schemas.pedido.orden_pedido_request_update import OrdenPedidoRequestUpdate
from app.application.use_cases.pedido.orden_pedido_UC.Crear import Crear
from app.application.use_cases.pedido.orden_pedido_UC.ObtenerPorId import ObtenerPorId
from app.application.use_cases.pedido.orden_pedido_UC.ObtenerTodos import ObtenerTodos
from app.application.use_cases.pedido.orden_pedido_UC.Actualizar import Actualizar

router = APIRouter(prefix="/orden_pedido", tags=["orden_pedido"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def obtener_todos(registro_usuario: int | None = None, 
                franja_id: int | None = None, 
                metodo_pago: str | None = None, 
                total: Decimal | None = None, 
                clave_idempotencia: str | None = None, 
                estado_pago: str | None = None, 
                id: int | None = None, 
                estado_pedido: str | None = None, 
                limite: int = Query(100, ge=1, le=500), 
                desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    filtros = {campo: valor for campo, valor in {
        "registro_usuario": registro_usuario,
        "franja_id": franja_id,
        "metodo_pago": metodo_pago,
        "total": total,
        "clave_idempotencia": clave_idempotencia,
        "estado_pago": estado_pago,
        "id": id,
        "estado_pedido": estado_pedido,
    }.items() if valor is not None}
    try:
        return ObtenerTodos(PostgresRepository(db)).ejecutar(limite, desplazamiento, filtros)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.get("/{id}")
def obtener_por_id(id: int, db=Depends(get_db)):
    try:
        return ObtenerPorId(PostgresRepository(db)).ejecutar(id)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.post("/", status_code=201)
def crear(request: OrdenPedidoRequest, db=Depends(get_db)):
    try:
        return Crear(PostgresRepository(db)).ejecutar(**request.model_dump())
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.patch("/{id}")
def actualizar(id: int, request: OrdenPedidoRequestUpdate, db=Depends(get_db)):
    try:
        return Actualizar(PostgresRepository(db)).ejecutar(id, request.model_dump(exclude_unset=True))
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error
