from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.exc import IntegrityError
from app.infrastructure.database.database import SessionLocal
from app.adapters.outbound.repositories.catalogo.postgres_producto_repository import PostgresRepository
from app.adapters.outbound.repositories.catalogo.postgres_categoria_repository import PostgresRepository as CategoriasPostgres
from app.application.dto.schemas.catalogo.producto_request import ProductoRequest
from app.application.dto.schemas.catalogo.producto_request_update import ProductoRequestUpdate
from app.application.use_cases.catalogo.producto_useCases.Crear import Crear
from app.application.use_cases.catalogo.producto_useCases.ObtenerPorId import ObtenerPorId
from app.application.use_cases.catalogo.producto_useCases.ObtenerTodos import ObtenerTodos
from app.application.use_cases.catalogo.producto_useCases.Actualizar import Actualizar
from app.application.use_cases.catalogo.producto_useCases.Eliminar import Eliminar
from app.adapters.inbound.api.dependencias.sesion import requerir_personal
from app.adapters.outbound.archivos.imagenes_cloudinary import ImagenesCloudinary, ErrorCloudinary
from app.application.use_cases.catalogo.producto_useCases.GuardarImagen import GuardarImagen
from app.application.use_cases.catalogo.producto_useCases.GuardarDocumento import GuardarDocumento
from app.adapters.outbound.archivos.documentos_locales import DocumentosLocales
from app.infrastructure.archivos import CARPETA_DOCUMENTOS, MAX_BYTES_DOCUMENTO
from app.infrastructure.archivos import MAX_BYTES_IMAGEN

router = APIRouter(prefix="/productos", tags=["producto"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Un documento técnico por producto; sesión y permiso de personal reutilizados.
@router.post("/{id}/documento")
def guardar_documento(id: int, documento: UploadFile = File(...),
                    db=Depends(get_db), identidad=Depends(requerir_personal)):
    try:
        contenido = documento.file.read(MAX_BYTES_DOCUMENTO + 1)
        if len(contenido) > MAX_BYTES_DOCUMENTO:
            raise HTTPException(413, "El PDF no puede superar 10 MB.")
        return GuardarDocumento(PostgresRepository(db), DocumentosLocales(CARPETA_DOCUMENTOS)).ejecutar(
            id, contenido, rol_responsable=identidad.rol)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "No se pudo actualizar el documento del producto.") from error
    finally:
        documento.file.close()

# Multipart mantiene el archivo fuera del JSON y limita la lectura a 5 MB + 1 byte.
@router.post("/{id}/imagen")
def guardar_imagen(id: int, imagen: UploadFile = File(...), db=Depends(get_db), identidad=Depends(requerir_personal)):

    try:
        contenido = imagen.file.read(MAX_BYTES_IMAGEN + 1)
        if len(contenido) > MAX_BYTES_IMAGEN:
            raise HTTPException(413, "La imagen no puede superar 5 MB.")
        return GuardarImagen(PostgresRepository(db), ImagenesCloudinary()).ejecutar(
            id, contenido, rol_responsable=identidad.rol)
    
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except ErrorCloudinary as error:
        raise HTTPException(error.estado_http, str(error)) from None
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "No se pudo actualizar la imagen del producto.") from error
    finally:
        imagen.file.close()

@router.get("/")
def obtener_todos(nombre: str | None = None, 
                precio: Decimal | None = None, 
                categoria_id: int | None = None, 
                stock_fisico: int | None = None, 
                stock_referencia: int | None = None, 
                descripcion: str | None = None, 
                imagen_url: str | None = None, 
                doc_tecnico_url: str | None = None, 
                porcentaje_escasez: Decimal | None = None,
                activo: bool = True, id: int | None = None, 
                stock_reservado: int | None = None, 
                stock_disponible: int | None = None, 
                limite: int = Query(100, ge=1, le=500), 
                desplazamiento: int = Query(0, ge=0), 
                db=Depends(get_db)):
    filtros = {campo: valor for campo, valor in {
        "nombre": nombre,
        "precio": precio,
        "categoria_id": categoria_id,
        "stock_fisico": stock_fisico,
        "stock_referencia": stock_referencia,
        "descripcion": descripcion,
        "imagen_url": imagen_url,
        "doc_tecnico_url": doc_tecnico_url,
        "porcentaje_escasez": porcentaje_escasez,
        "activo": activo,
        "id": id,
        "stock_reservado": stock_reservado,
        "stock_disponible": stock_disponible,
    }.items() if valor is not None}
    try:
        return ObtenerTodos(PostgresRepository(db)).ejecutar(limite, desplazamiento, filtros)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.get("/{id}")
def obtener_por_id(id: int, db=Depends(get_db)):
    try:
        return ObtenerPorId(PostgresRepository(db), CategoriasPostgres(db)).ejecutar(id)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.post("/", status_code=201)
def crear(request: ProductoRequest, db=Depends(get_db), identidad=Depends(requerir_personal)):
    try:
        return Crear(PostgresRepository(db)).ejecutar(**request.model_dump(), rol_responsable=identidad.rol)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.patch("/{id}")
def actualizar(id: int, request: ProductoRequestUpdate, db=Depends(get_db), identidad=Depends(requerir_personal)):
    try:
        return Actualizar(PostgresRepository(db)).ejecutar(id, request.model_dump(exclude_unset=True), rol_responsable=identidad.rol)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.delete("/{id}")
def eliminar(id: int, db=Depends(get_db), identidad=Depends(requerir_personal)):
    try:
        return Eliminar(PostgresRepository(db)).ejecutar(id, rol_responsable=identidad.rol)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error
