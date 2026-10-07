from fastapi import APIRouter, Depends, HTTPException, Query
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.pago.evento_pago_registro_request import EventoPagoRequest as Request
from app.adapters.outbound.repositories.pago.postgres_evento_pago_repository import PostgresRepository
from app.application.use_cases.pago.evento_pago_UC.Crear import Crear
from app.application.use_cases.pago.evento_pago_UC.ObtenerPorId import ObtenerPorId
from app.application.use_cases.pago.evento_pago_UC.ObtenerTodos import ObtenerTodos

router = APIRouter(prefix="/evento_pago", tags=["evento_pago"])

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
            pago_id=request.pago_id,
            accion=request.accion,
            status=request.status,
            status_detail=request.status_detail,
        ))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.pago.evento_pago_UC.ObtenerPorPago import ObtenerPorPago

@router.get("/buscar/pago_id/{pago_id}")
def obtenerporpago(pago_id: int, limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerPorPago(PostgresRepository(db)).ejecutar(pago_id, limite, desplazamiento)]
