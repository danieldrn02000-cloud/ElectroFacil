from app.domain.ports.lecturas_repository import LecturasRepository
from app.infrastructure.database import models as m
from sqlalchemy import or_, select
from app.domain.policies.elegibilidad_reembolso import espera_devolucion

# Mapa cerrado de modelos; ningún nombre de tabla o columna se toma del cliente.
MODELOS = {
    "categorias_sin_garantia": m.CategoriaSinGarantiaModel,
    "productos": m.ProductoModel, "carritos": m.CarritoModel, "items": m.ItemCarritoModel,
    "pedidos": m.OrdenPedidoModel, "detalles": m.DetallePedidoModel,
    "historial_pedidos": m.HistorialPedidoModel, "pagos": m.PagoVirtualModel,
    "eventos_pago": m.EventoPagoModel, "movimientos": m.MovimientoInventarioModel,
    "pagos_fisicos": m.OrdenPedidoModel,
    "sesiones": m.SesionUsuarioModel, "notificaciones": m.NotificacionModel,
    "usuarios": m.UsuarioModel, "franjas": m.FranjaRecoleccionModel,
    "reembolsos": m.ReembolsoModel, "informes": m.InformeModel,
}
PRIVADOS = {"password_hash", "token_hash", "token_recoleccion_hash", "codigo_recoleccion_hash", "recoleccion_cifrada", "devolucion_cifrada", "intentos_devolucion", "devolucion_bloqueada_hasta", "intentos_recoleccion", "recoleccion_bloqueada_hasta", "clave_idempotencia", "clave_evento", "clave_operacion", "contexto"}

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
            consulta = consulta.filter(or_(
                modelo.pedido_id.in_(select(m.OrdenPedidoModel.id).where(m.OrdenPedidoModel.registro_usuario==registro)),
                modelo.external_reference.in_(select(m.IntentoCheckoutModel.id).where(m.IntentoCheckoutModel.registro==registro))))

        elif recurso == "pagos_fisicos":
            # Una selección pendiente de mostrador no es un cobro: exigir entrega y pago confirmado.
            # Las devoluciones posteriores no borran del historial el cobro original.
            consulta = consulta.filter(modelo.metodo_pago.in_(['pago fisico con efectivo','pago fisico con tarjeta']),
                modelo.entregado_en.is_not(None), modelo.estado_pago.in_(['finalizado','reembolso','reembolso pendiente']))
            if cliente:
                consulta = consulta.filter(modelo.registro_usuario == registro)
        
        elif recurso == "reembolsos":
            if cliente:
                consulta = consulta.join(m.OrdenPedidoModel, modelo.pedido_id == m.OrdenPedidoModel.id).filter(m.OrdenPedidoModel.registro_usuario == registro)
            consulta = consulta.outerjoin(m.UsuarioModel, modelo.revisado_por_id == m.UsuarioModel.registro).add_columns(
                m.UsuarioModel.nombre, m.UsuarioModel.apellidos)
        
        elif recurso == "sesiones" and rol != "administrador":
            consulta = consulta.filter(modelo.usuario_registro == registro)
        
        elif recurso == "notificaciones" and cliente:
            consulta = consulta.filter(modelo.usuario_registro == registro)
        
        if recurso=='detalles':
            consulta=consulta.outerjoin(m.ProductoModel,modelo.producto_id==m.ProductoModel.id).outerjoin(m.CategoriaSinGarantiaModel,m.ProductoModel.categoria_id==m.CategoriaSinGarantiaModel.categoria_id).add_columns(m.ProductoModel.categoria_id,m.CategoriaSinGarantiaModel.id)
        # Ordenar antes de paginar mantiene la cronología entre páginas; el ID desempata fechas iguales.
        if recurso == 'pagos_fisicos':
            consulta = consulta.order_by(modelo.entregado_en.desc(), modelo.id.desc())
        elif recurso in {"movimientos", "reembolsos", "eventos_pago"}:
            fecha = modelo.registrado_en if recurso == "eventos_pago" else modelo.creado_en
            consulta = consulta.order_by(fecha.desc(), modelo.id.desc())
        else:
            orden = modelo.registro if recurso == "usuarios" else modelo.id
            consulta = consulta.order_by(orden)
        filas = consulta.offset(desplazamiento).limit(limite).all()

        if recurso == 'pedidos':
            return [{**publico(p), 'espera_devolucion': espera_devolucion(p),
                     'devolucion_solicitada': bool(p.devolucion_cifrada)} for p in filas]
        if recurso == 'pagos_fisicos':
            return [{'id':p.id, 'pedido_id':p.id, 'importe':str(p.total), 'status':'approved',
                'creado_en':p.entregado_en, 'aprobado_en':p.entregado_en,
                'metodo':'efectivo' if p.metodo_pago=='pago fisico con efectivo' else 'tarjeta'} for p in filas]
        
        if recurso=='detalles':return [{**publico(d),'categoria_id':categoria,'sin_garantia':exclusion is not None} for d,categoria,exclusion in filas]
        if recurso == "reembolsos":
            return [{**publico(r), "revisado_por_nombre": " ".join(filter(None, (nombre, apellidos))).strip() or None}
                    for r, nombre, apellidos in filas]
        if recurso == "items":
            return [{**publico(item), "producto": publico(producto)} for item, producto in filas]
        return [publico(fila) for fila in filas]
