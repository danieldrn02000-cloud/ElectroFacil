from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware 
from fastapi.staticfiles import StaticFiles
from app.infrastructure.archivos import CARPETA_IMAGENES, RUTA_IMAGENES, CARPETA_DOCUMENTOS, RUTA_DOCUMENTOS
from sqlalchemy import text
from app.infrastructure.database.database import engine
from dotenv import load_dotenv 
import os

from app.adapters.inbound.api.routes.usuario.usuario_router import (router as usuario_router)
from app.adapters.inbound.api.routes.usuario.sesiones_usuarios_router import (router as sesion_router)

from app.adapters.inbound.api.routes.catalogo.producto_router import (router as producto_router)
from app.adapters.inbound.api.routes.catalogo.categoria_router import (router as categoria_router)
from app.adapters.inbound.api.routes.catalogo.carrito_router import (router as carrito_router)
from app.adapters.inbound.api.routes.catalogo.item_carrito_router import (router as item_carrito_router)
from app.adapters.inbound.api.routes.catalogo.movimiento_inventario_router import (router as movimiento_inventario_router)

from app.adapters.inbound.api.routes.pedido.franja_recoleccion_router import (router as franja_router)
from app.adapters.inbound.api.routes.pedido.orden_pedido_router import (router as orden_pedido_router)  
from app.adapters.inbound.api.routes.pedido.detalle_pedido_router import (router as detalle_pedido_router)
from app.adapters.inbound.api.routes.pedido.historial_pedido_router import (router as historial_pedido_router)  

from app.adapters.inbound.api.routes.pago.pago_virtual_router import (router as pago_virtual_router)  
from app.adapters.inbound.api.routes.pago.evento_pago_router import (router as evento_pago_router)  
from app.adapters.inbound.api.routes.pago.reembolso_router import (router as reembolso_router)  

from app.adapters.inbound.api.routes.miscelaneos.informes_router import (router as informes_router)  
from app.adapters.inbound.api.routes.miscelaneos.notificaciones_router import (router as notificaciones_router)  
from app.adapters.inbound.api.routes.miscelaneos.sugerencias_router import router as sugerencias_router

from app.adapters.inbound.api.dependencias.sesion import requerir_sesion
from app.adapters.inbound.api.dependencias.sesion import requerir_personal
from app.adapters.inbound.api.dependencias.flujo_carrito import solo_lectura_legacy
from app.adapters.inbound.api.dependencias.reembolsos import solo_lectura_reembolsos_legacy

from app.infrastructure.archivos import CARPETA_ICONOS, RUTA_ICONOS

from app.adapters.outbound.eventos.postgres_pedidos import ciclo_avisos

app = FastAPI(
    lifespan=ciclo_avisos,
    title="ElectroFacil API",
    description="API REST del sistema electroFacil",
    version="0.1.0"
)

from fastapi.exceptions import RequestValidationError
from app.adapters.inbound.api.errores_password import error_validacion
app.add_exception_handler(RequestValidationError, error_validacion)

# Archivos públicos del catálogo; las operaciones de subida sí requieren personal.
CARPETA_IMAGENES.mkdir(parents=True, exist_ok=True)
app.mount(RUTA_IMAGENES, StaticFiles(directory=str(CARPETA_IMAGENES)), name="imagenes-productos")
CARPETA_DOCUMENTOS.mkdir(parents=True, exist_ok=True)
app.mount(RUTA_DOCUMENTOS, StaticFiles(directory=str(CARPETA_DOCUMENTOS)), name="documentos-productos")

CARPETA_ICONOS.mkdir(parents=True, exist_ok=True)
app.mount(RUTA_ICONOS, StaticFiles(directory=str(CARPETA_ICONOS)), name="iconos-categorias")

#Implementacion de CORS, es un mecanismo del navegador que controla si el JS de un sitio puede leer respuestas de backend ubicado en otro origen
#Permite el registro desde esos origenes durante desarollo.
#Amplia metodos y configura el dominio real cuando se conecten otras operaciones.
load_dotenv()
origenes= [
    origen.strip()
    for origen in os.environ["CORS_ORIGINS"].split(",")
    if origen.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origenes,
    allow_credentials=True,
    allow_methods=["POST","GET", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"]
)

@app.get("/db-test", dependencies=[Depends(requerir_sesion)])
def database_test():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        return {"database":result.scalar()}

app.include_router(usuario_router)
app.include_router(sesion_router)

# Todos los módulos de negocio requieren una sesión vigente antes de ejecutar su acción.
app.include_router(categoria_router, dependencies=[Depends(requerir_sesion)])
app.include_router(producto_router, dependencies=[Depends(requerir_sesion)])
app.include_router(carrito_router, dependencies=[Depends(requerir_personal), Depends(solo_lectura_legacy)])
app.include_router(item_carrito_router, dependencies=[Depends(requerir_personal), Depends(solo_lectura_legacy)])
app.include_router(movimiento_inventario_router, dependencies=[Depends(requerir_personal), Depends(solo_lectura_legacy)])

#modulo de pedidos:
app.include_router(franja_router, dependencies=[Depends(requerir_personal), Depends(solo_lectura_legacy)])
app.include_router(orden_pedido_router, dependencies=[Depends(requerir_personal), Depends(solo_lectura_legacy)])
app.include_router(detalle_pedido_router, dependencies=[Depends(requerir_personal), Depends(solo_lectura_legacy)])
app.include_router(historial_pedido_router, dependencies=[Depends(requerir_personal), Depends(solo_lectura_legacy)])

#modulo de pagos:
app.include_router(pago_virtual_router, dependencies=[Depends(requerir_sesion)])
app.include_router(evento_pago_router, dependencies=[Depends(requerir_sesion)])
# Las solicitudes del cliente usan un caso de uso propio: el CRUD no puede aprobarlas ni filtrarlas por pago virtual.
app.include_router(reembolso_router, dependencies=[Depends(requerir_personal), Depends(solo_lectura_reembolsos_legacy)])

#miscelaneos
app.include_router(notificaciones_router, dependencies=[Depends(requerir_sesion)])
app.include_router(informes_router, dependencies=[Depends(requerir_sesion)])
app.include_router(sugerencias_router)

# Proyecciones GET para las interfaces, con autorización por usuario y rol.
from app.adapters.inbound.api.routes.lecturas_router import router as lecturas_router
app.include_router(lecturas_router)

# El alta pública de clientes requiere verificar el correo antes de crear la cuenta.
from app.adapters.inbound.api.routes.usuario.registro_router import router as registro_router
app.include_router(registro_router)

# Altas administrativas verificadas y contraseña; el cambio autenticado no envía correo.
from app.adapters.inbound.api.routes.usuario.cuenta_router import router as cuenta_router
app.include_router(cuenta_router)

# Estado y sesiones de usuarios: las decisiones requieren un administrador autenticado.
from app.adapters.inbound.api.routes.usuario.administracion_usuarios_router import router as administracion_usuarios_router
app.include_router(administracion_usuarios_router)

# Carrito propio y venta de mostrador: precio, stock, detalles y cierre se guardan juntos.
from app.adapters.inbound.api.routes.catalogo.carrito_actual_router import router as carrito_actual_router
app.include_router(carrito_actual_router)

# Ajustes físicos con historial y referencia manual en una transacción.
from app.adapters.inbound.api.routes.catalogo.abastecimiento_router import router as abastecimiento_router
app.include_router(abastecimiento_router)

from app.adapters.inbound.api.routes.pedido.flujo_pedido_router import router as flujo_pedido_router
app.include_router(flujo_pedido_router)
from app.adapters.inbound.api.routes.pedido.cambios_pedido_router import router as cambios_pedido_router
app.include_router(cambios_pedido_router)

# Webhook público firmado; el resto de Checkout requiere la sesión del cliente.
from app.adapters.inbound.api.routes.pago.checkout_router import router as checkout_router
app.include_router(checkout_router)

from app.adapters.inbound.api.routes.pago.reembolso_cliente_router import router as reembolso_cliente_router
app.include_router(reembolso_cliente_router)

from app.adapters.inbound.api.routes.pago.reembolso_personal_router import router as reembolso_personal_router
app.include_router(reembolso_personal_router)
