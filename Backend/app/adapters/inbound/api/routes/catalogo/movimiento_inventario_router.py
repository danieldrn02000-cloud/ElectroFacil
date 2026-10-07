from fastapi import APIRouter, Depends, HTTPException, Query
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.catalogo.movimiento_inventario_request import MovimientoInventarioRequest as Request
from app.adapters.outbound.repositories.catalogo.postgres_movimiento_inventario_repository import PostgresRepository
from app.application.use_cases.catalogo.movimiento_inventario_UC.Crear import Crear
from app.application.use_cases.catalogo.movimiento_inventario_UC.ObtenerPorId import ObtenerPorId
from app.application.use_cases.catalogo.movimiento_inventario_UC.ObtenerTodos import ObtenerTodos

router = APIRouter(prefix="/movimiento_inventario", tags=["movimiento_inventario"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def respuesta(entidad):
    if entidad is None:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    valores = vars(entidad).copy()
    valores.pop("token_hash", None)
    return valores

@router.get("/")
def obtener_todo(limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerTodos(PostgresRepository(db)).ejecutar(limite, desplazamiento)]

@router.get("/{id}")
def obtener(id: int, db=Depends(get_db)):
    return respuesta(ObtenerPorId(PostgresRepository(db)).ejecutar(id))

@router.post("/", status_code=201)
def crear(request: Request, db=Depends(get_db)):
    try:
        return respuesta(Crear(PostgresRepository(db)).ejecutar(
            producto_id=request.producto_id,
            tipo=request.tipo,
            motivo=request.motivo,
            clave_operacion=request.clave_operacion,
            delta_fisico=request.delta_fisico,
            delta_reservado=request.delta_reservado,
            responsable_registro=request.responsable_registro,
            pedido_id=request.pedido_id,
        ))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.catalogo.movimiento_inventario_UC.ObtenerPorProducto import ObtenerPorProducto

@router.get("/buscar/producto_id/{producto_id}")
def obtenerporproducto(producto_id: int, limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerPorProducto(PostgresRepository(db)).ejecutar(producto_id, limite, desplazamiento)]

from app.application.use_cases.catalogo.movimiento_inventario_UC.ObtenerPorPedido import ObtenerPorPedido

@router.get("/buscar/pedido_id/{pedido_id}")
def obtenerporpedido(pedido_id: int, limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerPorPedido(PostgresRepository(db)).ejecutar(pedido_id, limite, desplazamiento)]
