from fastapi import Cookie, Depends, HTTPException, Response

from app.application.dto.outputs.sesion.resultado_mi_sesion import ResultadoMiSesion
from app.application.use_cases.usuario.sesiones_usuario_UC.AutenticarSesion import (
    AutenticarSesion,
    SesionNoValida,
)
from app.adapters.outbound.repositories.usuario.postgres_sesiones_usuarios_repository import PostgresRepository as SesionesPostgres
from app.adapters.outbound.repositories.usuario.postgres_usuario_repository import PostgresRepository as UsuariosPostgres
from app.infrastructure.database.database import SessionLocal
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo


# Recursos HTTP: abrir y cerrar la conexión usada para autenticar esta petición.
def get_db_sesion():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Adaptador de autenticación: cookie HTTP -> caso de uso -> identidad pública o 401.
def requerir_sesion(
    response: Response,
    sesion: str | None = Cookie(default=None),
    db=Depends(get_db_sesion),
) -> ResultadoMiSesion:
    
    response.headers["Cache-Control"] = "no-store"
    try:
        return AutenticarSesion(
            usuarios=UsuariosPostgres(db),
            sesiones=SesionesPostgres(db),
        ).ejecutar(sesion)
    
    except SesionNoValida as error:
        raise HTTPException(
            status_code=401,
            detail=str(error),
            headers={"Cache-Control": "no-store"},
        ) from error


# Autorización del catálogo: usar el rol recuperado por el backend, nunca uno del body.
def requerir_personal(identidad: ResultadoMiSesion = Depends(requerir_sesion)) -> ResultadoMiSesion:
    try:
        autorizar_gestion_catalogo(identidad.rol)
    except PermissionError as error:
        raise HTTPException(403, str(error)) from error
    return identidad


# El rol se comprueba con la identidad recuperada de PostgreSQL.
def requerir_administrador(identidad: ResultadoMiSesion = Depends(requerir_sesion)) -> ResultadoMiSesion:
    if identidad.rol != "administrador":
        raise HTTPException(403, "Solo el administrador puede realizar esta operación.")
    return identidad
