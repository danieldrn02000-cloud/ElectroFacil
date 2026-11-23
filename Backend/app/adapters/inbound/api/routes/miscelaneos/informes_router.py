from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from app.adapters.inbound.api.dependencias.sesion import requerir_personal
from app.application.use_cases.miscelaneos.informes_UC.ConsultarSemanal import ConsultarSemanal
from app.adapters.outbound.repositories.miscelaneos.postgres_informe_semanal_repository import PostgresInformeSemanalRepository
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.miscelaneos.informes_request import InformeRequest as Request
from app.adapters.outbound.repositories.miscelaneos.postgres_informes_repository import PostgresRepository
from app.application.use_cases.miscelaneos.informes_UC.Crear import Crear
from app.application.use_cases.miscelaneos.informes_UC.ObtenerPorId import ObtenerPorId
from app.application.use_cases.miscelaneos.informes_UC.ObtenerTodos import ObtenerTodos

router = APIRouter(prefix="/informes", tags=["informes"])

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
def obtener_todo(tipo: str | None = None, 
                fecha_inicio: date | None = None, 
                fecha_final: date | None = None, 
                limite: int = Query(100, ge=1, le=500), 
                desplazamiento: int = Query(0, ge=0), 
                db=Depends(get_db)):
    filtros = {campo: valor for campo, valor in {"tipo": tipo, "fecha_inicio": fecha_inicio, "fecha_final": fecha_final}.items() if valor is not None}
    return [respuesta(e) for e in ObtenerTodos(PostgresRepository(db)).ejecutar(limite, desplazamiento, filtros)]

@router.get('/semanal')
def semanal(response: Response, semana: date | None = None, actor=Depends(requerir_personal), db=Depends(get_db)):
    response.headers['Cache-Control'] = 'no-store'
    try:
        # Las agregaciones del informe comparten una instantánea, incluso si hay ventas concurrentes.
        db.connection(execution_options={'isolation_level': 'REPEATABLE READ'})
        return ConsultarSemanal(PostgresInformeSemanalRepository(db)).ejecutar(actor, semana)
    except (ValueError, OverflowError) as error:
        raise HTTPException(400, 'Elige una fecha válida de la semana actual o de una anterior.') from error


@router.get("/{id}")
def obtener(id: int, db=Depends(get_db)):
    return respuesta(ObtenerPorId(PostgresRepository(db)).ejecutar(id))

@router.post("/", status_code=201)
def crear(request: Request, db=Depends(get_db)):
    try:
        return respuesta(Crear(PostgresRepository(db)).ejecutar(
            tipo=request.tipo,
            archivo=request.archivo,
            fecha_inicio=request.fecha_inicio,
            fecha_final=request.fecha_final,
        ))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.miscelaneos.informes_UC.ObtenerArchivo import ObtenerArchivo

@router.get("/{id}/archivo")
def obtener_archivo(id: int, db=Depends(get_db)):
    archivo = ObtenerArchivo(PostgresRepository(db)).ejecutar(id)
    if archivo is None:
        raise HTTPException(status_code=404, detail="Informe no encontrado")
    return {"archivo": archivo}
