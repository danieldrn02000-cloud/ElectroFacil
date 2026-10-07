from fastapi import APIRouter, Depends, HTTPException, Query
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.pago.pago_virtual_request import PagoVirtualRequest as Request
from app.adapters.outbound.repositories.pago.postgres_pago_virtual_repository import PostgresRepository
from app.application.use_cases.pago.pago_virtual_UC.Crear import Crear
from app.application.use_cases.pago.pago_virtual_UC.ObtenerPorId import ObtenerPorId
from app.application.use_cases.pago.pago_virtual_UC.ObtenerTodos import ObtenerTodos

router = APIRouter(prefix="/pago_virtual", tags=["pago_virtual"])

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
            pedido_id=request.pedido_id,
            importe=request.importe,
            external_reference=request.external_reference,
            moneda=request.moneda,
        ))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.pago.pago_virtual_UC.Sincronizar import Sincronizar
from app.application.dto.schemas.pago.pago_virtual_sincronizar_request import PagoVirtualSincronizarRequest

@router.patch("/{id}/sincronizar")
def sincronizar(id: int, request: PagoVirtualSincronizarRequest, db=Depends(get_db)):
    try:
        return respuesta(Sincronizar(PostgresRepository(db)).ejecutar(id,
        status=request.status, 
        status_detail=request.status_detail, 
        mercadopago_payment_id=request.mercadopago_payment_id, 
        importe_reembolsado=request.importe_reembolsado, 
        metodo_pago_id=request.metodo_pago_id, 
        tipo_pago_id=request.tipo_pago_id, 
        aprobado_en=request.aprobado_en))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.pago.pago_virtual_UC.AsignarPreferencia import AsignarPreferencia
from app.application.dto.schemas.pago.pago_virtual_asignarpreferencia_request import PagoVirtualAsignarPreferenciaRequest

@router.patch("/{id}/asignarpreferencia")
def asignarpreferencia(id: int, request: PagoVirtualAsignarPreferenciaRequest, db=Depends(get_db)):
    try:
        return respuesta(AsignarPreferencia(PostgresRepository(db)).ejecutar(id,
        mercadopago_preference_id=request.mercadopago_preference_id))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.pago.pago_virtual_UC.ObtenerPorPedido import ObtenerPorPedido

@router.get("/buscar/pedido_id/{pedido_id}")
def obtenerporpedido(pedido_id: int, limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerPorPedido(PostgresRepository(db)).ejecutar(pedido_id, limite, desplazamiento)]

from app.application.use_cases.pago.pago_virtual_UC.ObtenerPorPaymentId import ObtenerPorPaymentId

@router.get("/buscar/mercadopago_payment_id/{mercadopago_payment_id}")
def obtenerporpaymentid(mercadopago_payment_id: str, limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerPorPaymentId(PostgresRepository(db)).ejecutar(mercadopago_payment_id, limite, desplazamiento)]
