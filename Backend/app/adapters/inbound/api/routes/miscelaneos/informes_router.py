from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Response
from app.adapters.inbound.api.dependencias.sesion import requerir_personal
from app.application.use_cases.miscelaneos.informes_UC.ConsultarSemanal import ConsultarSemanal
from app.adapters.outbound.repositories.miscelaneos.postgres_informe_semanal_repository import PostgresInformeSemanalRepository
from app.adapters.inbound.api.dependencias.sesion import get_db_sesion as get_db

router = APIRouter(prefix="/informes", tags=["informes"])

@router.get('/semanal')
def semanal(response: Response, semana: date | None = None, actor=Depends(requerir_personal), db=Depends(get_db)):
    response.headers['Cache-Control'] = 'no-store'
    try:
        # Las agregaciones del informe comparten una instantánea, incluso si hay ventas concurrentes.
        db.connection(execution_options={'isolation_level': 'REPEATABLE READ'})
        return ConsultarSemanal(PostgresInformeSemanalRepository(db)).ejecutar(actor, semana)
    except (ValueError, OverflowError) as error:
        raise HTTPException(400, 'Elige una fecha válida de la semana actual o de una anterior.') from error
