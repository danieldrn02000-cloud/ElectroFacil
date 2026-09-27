from fastapi import APIRouter, Depends #APIRouter permite agrupar endpoints relacionados
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.producto_request import ProductoRequest #request 
from app.adapters.outbound.persistence.repositories.postgres_producto_repository import(
    PostgresProductoRepository as po) #repositorio
#casos de uso:
from app.application.use_cases.producto_useCases.Crear import Crear
from app.application.use_cases.producto_useCases.Actualizar import Actualizar

router= APIRouter(
    prefix="/productos",
    tags=["Productos"]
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
def obtener(
    db=Depends(get_db)
): 
    repositorio = po(db)
    return repositorio.obtener_todos()

@router.get("/{id}")
def obtener(
    id: int,
    db=Depends(get_db)
): 
    repositorio = po(db)
    return repositorio.obtener_por_id(id)

@router.post("/")
def crear(
    request: ProductoRequest,
    db=Depends(get_db)
): 
    repositorio = po(db)
    caso_uso = Crear(repositorio)

    return caso_uso.ejecutar(
        nombre= request.nombre,
        descripcion= request.descripcion,
        precio= request.precio,
        categoria_id= request.categoria_id,
        stock_fisico= request.stock_fisico,
        stock_referencia= request.stock_referencia,
        imagen_url= request.imagen_url,
        doc_tecnico_url= request.doc_tecnico
    )


@router.put("/{id}")
def actualizar(
    id:int,
    request:ProductoRequest,
    db=Depends(get_db)
): 
    repositorio = po(db)
    caso_uso = Actualizar(repositorio)

    return caso_uso.ejecutar(
        id=id,
        nombre= request.nombre,
        descripcion= request.descripcion,
        precio= request.precio,
        categoria_id= request.categoria_id,
        stock_fisico= request.stock_fisico,
        stock_referencia= request.stock_referencia,
        imagen_url= request.imagen_url,
        doc_tecnico_url= request.doc_tecnico,
    )


@router.delete("/{id}")
def Eliminar(
    id: int,
    db = Depends(get_db)
):
    repositorio = po(db)
    return repositorio.eliminar(id)