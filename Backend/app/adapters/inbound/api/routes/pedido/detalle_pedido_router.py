from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from app.infrastructure.database.database import SessionLocal
from app.adapters.outbound.repositories.pedido.postgres_detalle_pedido_repository import PostgresRepository
from app.application.dto.schemas.pedido.detalle_pedido_request import DetallePedidoRequest
from app.application.use_cases.pedido.detalle_pedido_UC.Crear import Crear
from app.application.use_cases.pedido.detalle_pedido_UC.ObtenerPorId import ObtenerPorId
from app.application.use_cases.pedido.detalle_pedido_UC.ObtenerTodos import ObtenerTodos
from app.application.use_cases.pedido.detalle_pedido_UC.eliminar import Eliminar
router = APIRouter(prefix="/detalle_pedido", tags=["detalle_pedido"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def obtener_todos(orden_pedido_id: int | None = None, producto_id: int | None = None, cantidad: int | None = None, precio_unitario: Decimal | None = None, nombre_producto: str | None = None, activo: bool | None = None, id: int | None = None, limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    filtros = {campo: valor for campo, valor in {
        "orden_pedido_id": orden_pedido_id,
        "producto_id": producto_id,
        "cantidad": cantidad,
        "precio_unitario": precio_unitario,
        "nombre_producto": nombre_producto,
        "activo": activo,
        "id": id,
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
def crear(request: DetallePedidoRequest, db=Depends(get_db)):
    try:
        return Crear(PostgresRepository(db)).ejecutar(**request.model_dump())
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.delete("/{id}")
def eliminar(id: int, db=Depends(get_db)):
    try:
        return Eliminar(PostgresRepository(db)).ejecutar(id)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error
