from fastapi import APIRouter, Depends #APIRouter permite agrupar endpoints relacionados
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.catalogo.producto_request import ProductoRequest #request 
from app.application.dto.schemas.catalogo.producto_request_update import ProductoRequestUpdate
from app.adapters.outbound.repositories.catalogo.postgres_producto_repository import(
    PostgresProductoRepository as po) #repositorio
#casos de uso:
from app.application.use_cases.catalogo.producto_useCases.Crear import Crear
from app.application.use_cases.catalogo.producto_useCases.Actualizar import Actualizar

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
        doc_tecnico_url= request.doc_tecnico,
        porcentaje_escasez= request.porcentaje_escasez
    )


@router.put("/{id}")
def actualizar(
    id:int,
    request:ProductoRequestUpdate,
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
        stock_reservado= request.stock_reservado,
        porcentaje_escasez= request.porcentaje_escasez
    )


@router.delete("/{id}")
def Eliminar(
    id: int,
    db = Depends(get_db)
):
    repositorio = po(db)
    return repositorio.eliminar(id)