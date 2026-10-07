from fastapi import APIRouter, Depends, HTTPException, Query
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.pago.reembolso_solicitud_request import ReembolsoRequest as Request
from app.adapters.outbound.repositories.pago.postgres_reembolso_solicitud_repository import PostgresRepository
from app.application.use_cases.pago.reembolso_solicitud_UC.Crear import Crear
from app.application.use_cases.pago.reembolso_solicitud_UC.ObtenerPorId import ObtenerPorId
from app.application.use_cases.pago.reembolso_solicitud_UC.ObtenerTodos import ObtenerTodos

router = APIRouter(prefix="/reembolso", tags=["reembolso"])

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
            importe=request.importe,
            motivo=request.motivo,
        ))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.pago.reembolso_solicitud_UC.Aceptar import Aceptar
from app.application.dto.schemas.pago.reembolso_solicitud_aceptar_request import ReembolsoAceptarRequest

@router.patch("/{id}/aceptar")
def aceptar(id: int, request: ReembolsoAceptarRequest, db=Depends(get_db)):
    try:
        return respuesta(Aceptar(PostgresRepository(db)).ejecutar(id, revisado_por_id=request.revisado_por_id, observacion_revision=request.observacion_revision))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.pago.reembolso_solicitud_UC.Rechazar import Rechazar
from app.application.dto.schemas.pago.reembolso_solicitud_rechazar_request import ReembolsoRechazarRequest

@router.patch("/{id}/rechazar")
def rechazar(id: int, request: ReembolsoRechazarRequest, db=Depends(get_db)):
    try:
        return respuesta(Rechazar(PostgresRepository(db)).ejecutar(id, revisado_por_id=request.revisado_por_id, observacion_revision=request.observacion_revision))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.pago.reembolso_solicitud_UC.MarcarProcesando import MarcarProcesando

@router.patch("/{id}/marcarprocesando")
def marcarprocesando(id: int, db=Depends(get_db)):
    try:
        return respuesta(MarcarProcesando(PostgresRepository(db)).ejecutar(id))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.pago.reembolso_solicitud_UC.RegistrarResultado import RegistrarResultado
from app.application.dto.schemas.pago.reembolso_solicitud_registrarresultado_request import ReembolsoRegistrarResultadoRequest

@router.patch("/{id}/registrarresultado")
def registrarresultado(id: int, request: ReembolsoRegistrarResultadoRequest, db=Depends(get_db)):
    try:
        return respuesta(RegistrarResultado(PostgresRepository(db)).ejecutar(id, status_mp=request.status_mp, mercadopago_refund_id=request.mercadopago_refund_id, creado_en_mp=request.creado_en_mp, observacion_revision=request.observacion_revision))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.pago.reembolso_solicitud_UC.ObtenerPorPago import ObtenerPorPago

@router.get("/buscar/pago_id/{pago_id}")
def obtenerporpago(pago_id: int, limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerPorPago(PostgresRepository(db)).ejecutar(pago_id, limite, desplazamiento)]
