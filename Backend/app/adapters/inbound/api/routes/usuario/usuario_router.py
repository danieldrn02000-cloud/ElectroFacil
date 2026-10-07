from fastapi import APIRouter, Depends #APIRouter permite agrupar endpoints relacionados
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.usuario.usuario_request import UsuarioRequest #request 
from app.adapters.outbound.repositories.usuario.postgres_usuario_repository import(
    PostgresUsuarioRepository) #repositorio
#casos de uso:
from app.application.use_cases.usuario.usuario_useCases.Crear import CrearUsuario
from app.application.use_cases.usuario.usuario_useCases.Actualizar import ActualizarUsuario
from app.application.dto.schemas.usuario.usuario_request_update import UsuarioRequestUpdate #request 

router= APIRouter(
    prefix="/usuarios", 
    tags=["Usuarios"]
)

#Inicar sesion de la base de datos
def get_db():
    db=SessionLocal()

    try:
        yield db
    finally:
        db.close()


@router.get("/")
def obtener(
    db=Depends(get_db)
): 
    repositorio = PostgresUsuarioRepository(db)
    return repositorio.obtener_todos()

@router.get("/{registro}")
def obtener(
    registro: int,
    db=Depends(get_db)
): 
    repositorio = PostgresUsuarioRepository(db)
    return repositorio.obtener_por_id(registro)


@router.post("/")
def crear(
    request: UsuarioRequest,
    db=Depends(get_db)
): 
    repositorio = PostgresUsuarioRepository(db)
    caso_uso = CrearUsuario(repositorio)

    return caso_uso.ejecutar(
        registro= request.registro,
        nombre= request.nombre,
        apellidos= request.apellidos,
        correo= request.correo,
        password= request.password_hash,
        rol= request.rol
    )


@router.put("/{registro}")
def actualizar(
    registro: int,
    request:UsuarioRequestUpdate,
    db=Depends(get_db)
): 
    repositorio = PostgresUsuarioRepository(db)
    caso_uso = ActualizarUsuario(repositorio)

    return caso_uso.ejecutar(
        registro = registro,
        nombre= request.nombre,
        apellidos= request.apellidos,
        correo= request.correo,
        password= request.password_hash,
        rol= request.rol
    )


@router.delete("/{registro}")
def Eliminar(
    registro: int,
    db = Depends(get_db)
):
    repositorio = PostgresUsuarioRepository(db)
    return repositorio.eliminar(registro)