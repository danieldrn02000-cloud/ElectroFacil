from fastapi import APIRouter, Depends #APIRouter permite agrupar endpoints relacionados
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.catalogo.carrito_request import  Request #request 
from app.adapters.outbound.repositories.catalogo.postgres_carrito_repository import(
    PostgresRepository) #repositorio
#casos de uso:
from app.application.use_cases.catalogo.carrito_useCases.Crear import Crear
from app.application.use_cases.catalogo.carrito_useCases.Actualizar import Actualizar
from app.adapters.outbound.repositories.postgres_usuario_repository import(
    PostgresUsuarioRepository )

router= APIRouter(
    prefix="/carrito",
    tags=["Carrito"]
)

#Inicar sesion de la base de datos
def get_db():
    db=SessionLocal()

    try:
        yield db
    finally:
        db.close()


#endpoint GET/categorias
@router.get("/")
def obtener_todo(
    db=Depends(get_db)
): 
    repositorio = PostgresRepository(db)
    return repositorio.obtener_todos()

@router.get("/{id}")
def obtener(
    id: int,
    db=Depends(get_db)
): 
    repositorio = PostgresRepository(db)
    return repositorio.obtener_por_id(id)


@router.post("/")
def crear_categoria(
    request: Request,
    db=Depends(get_db)
): 
    repositorio = PostgresRepository(db)
    repositorioUsuario = PostgresUsuarioRepository(db)
    caso_uso = Crear(repositorio,repositorioUsuario )

    return caso_uso.ejecutar(
        registro_usuario= request.registro_usuario
    )


@router.put("/{id}")
def actualizar(
    id:int,
    request:Request,
    db=Depends(get_db)
): 
    repositorio = PostgresRepository(db)
    repositorioUsuario = PostgresUsuarioRepository(db)
    caso_uso = Actualizar(repositorio,repositorioUsuario, id)

    return caso_uso.ejecutar(
        registro_usuario= request.registro_usuario
    )


@router.delete("/{id}")
def Eliminar(
    id: int,
    db = Depends(get_db)
):
    repositorio = PostgresRepository(db)
    return repositorio.eliminar(id)