from app.domain.ports.lecturas_repository import LecturasRepository
from app.infrastructure.database import models as m

# Mapa cerrado de modelos; ningún nombre de tabla o columna se toma del cliente.
MODELOS = {
    "productos": m.ProductoModel, "carritos": m.CarritoModel, "items": m.ItemCarritoModel,
    "pedidos": m.OrdenPedidoModel, "detalles": m.DetallePedidoModel,
    "historial_pedidos": m.HistorialPedidoModel, "pagos": m.PagoVirtualModel,
    "eventos_pago": m.EventoPagoModel, "movimientos": m.MovimientoInventarioModel,
    "sesiones": m.SesionUsuarioModel, "notificaciones": m.NotificacionModel,
    "usuarios": m.UsuarioModel, "franjas": m.FranjaRecoleccionModel,
    "reembolsos": m.ReembolsoModel, "informes": m.InformeModel,
}
PRIVADOS = {"password_hash", "token_hash", "token_recoleccion_hash", "codigo_recoleccion_hash", "recoleccion_cifrada", "intentos_recoleccion", "recoleccion_bloqueada_hasta", "clave_idempotencia", "clave_evento", "clave_operacion", "contexto"}

#metodo que excluye los datos privados
def publico(entidad):
    return {c.name: getattr(entidad, c.name) for c in entidad.__table__.columns if c.name not in PRIVADOS}


class PostgresLecturasRepository(LecturasRepository):
    def __init__(self, db):
        self.db = db

    # Propiedad y relaciones se resuelven en SQL antes de paginar o serializar.
    def listar(self, recurso, registro, rol, limite, desplazamiento):
        modelo = MODELOS[recurso] 
        consulta = self.db.query(modelo)
        cliente = rol == "cliente"

        # El catálogo solo carga productos activos de categorías activas, para cualquier rol.
        if recurso == "productos":
            consulta = consulta.join(m.CategoriaModel, modelo.categoria_id == m.CategoriaModel.id).filter(
                modelo.activo.is_(True), m.CategoriaModel.activa.is_(True),
            )

        elif recurso == "carritos":
            consulta = consulta.filter(modelo.registro_usuario == registro, modelo.estado.is_(True))

        elif recurso == "items":
            consulta = consulta.join(m.CarritoModel, modelo.carrito_id == m.CarritoModel.id).filter(
                m.CarritoModel.registro_usuario == registro, m.CarritoModel.estado.is_(True), modelo.activo.is_(True),
            ).add_entity(m.ProductoModel).join(m.ProductoModel, modelo.producto_id == m.ProductoModel.id)

        elif recurso == "pedidos" and cliente:
            consulta = consulta.filter(modelo.registro_usuario == registro)
        
        elif recurso in {"detalles", "historial_pedidos"} and cliente:
            consulta = consulta.join(m.OrdenPedidoModel, modelo.orden_pedido_id == m.OrdenPedidoModel.id).filter(m.OrdenPedidoModel.registro_usuario == registro)
        
        elif recurso == "pagos" and cliente:
            consulta = consulta.join(m.OrdenPedidoModel, modelo.pedido_id == m.OrdenPedidoModel.id).filter(m.OrdenPedidoModel.registro_usuario == registro)
        
        elif recurso == "reembolsos" and cliente:
            consulta = consulta.join(m.PagoVirtualModel, modelo.pago_id == m.PagoVirtualModel.id).join(m.OrdenPedidoModel, m.PagoVirtualModel.pedido_id == m.OrdenPedidoModel.id).filter(m.OrdenPedidoModel.registro_usuario == registro)
        
        elif recurso == "sesiones" and rol != "administrador":
            consulta = consulta.filter(modelo.usuario_registro == registro)
        
        elif recurso == "notificaciones" and cliente:
            consulta = consulta.filter(modelo.usuario_registro == registro)
        
        # Ordenar antes de paginar mantiene la cronología entre páginas; el ID desempata fechas iguales.
        if recurso in {"movimientos", "reembolsos", "eventos_pago"}:
            fecha = modelo.registrado_en if recurso == "eventos_pago" else modelo.creado_en
            consulta = consulta.order_by(fecha.desc(), modelo.id.desc())
        else:
            orden = modelo.registro if recurso == "usuarios" else modelo.id
            consulta = consulta.order_by(orden)
        filas = consulta.offset(desplazamiento).limit(limite).all()
        
        if recurso == "items":
            return [{**publico(item), "producto": publico(producto)} for item, producto in filas]
        return [publico(fila) for fila in filas]
