from app.adapters.outbound.eventos.correos_pedidos import encolar_correo, encolar_pedido_creado
from app.domain.policies.plazos_recoleccion import limites_recoleccion
from app.adapters.outbound.pagos.pago_pedido_existente import verificar_sin_pago_en_curso
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from app.domain.policies.disponibilidad_producto import estado_disponibilidad, ProductosNoDisponibles
from sqlalchemy import text
from app.adapters.outbound.eventos.postgres_notificaciones import notificar_pedidos, registrar_aviso_pedido
from app.domain.ports.pedido.flujo_pedido_repository import FlujoPedidoRepository
from app.domain.policies.pedido_programado import validar_fecha
from app.domain.policies.carrito_y_mostrador import total_carrito, validar_existencias, METODOS_MOSTRADOR
from app.domain.policies.stock_referencia import porcentaje_referencia
from app.domain.policies.recoleccion_pedido import recoleccion_vigente, IntentosRecoleccionExcedidos
from app.domain.ports.pedido.credenciales_recoleccion import CredencialesRecoleccion
from app.infrastructure.database import models as m
from app.adapters.outbound.repositories.catalogo.postgres_carrito_actual_repository import PostgresCarritoActualRepository
from app.adapters.outbound.repositories.pedido.postgres_franja_recoleccion_repository import PostgresRepository as Franjas
from app.application.use_cases.pedido.franja_recoleccion_UC.ReservarFranja import ReservarFranja

# Usuario → carrito/pedido → productos por ID → franja. Pedido, reservas y evento confirman juntos.
class PostgresFlujoPedidoRepository(FlujoPedidoRepository):
    def __init__(self, db, credenciales: CredencialesRecoleccion):
        self.db = db
        self.carritos = PostgresCarritoActualRepository(db)
        self.credenciales = credenciales #se reciben aora crendeicnales

    #Genera las credenciales cuando todavia no existe la copia cifrada
    def _asegurar_credenciales(self, pedido):
        if not pedido.recoleccion_cifrada:
            for campo, valor in self.credenciales.generar(pedido.id).items():
                setattr(pedido, campo, valor)

    #recoleccion permite al propietario consultar sus códigos. Esta función recibe actor e id del pedido
    def recoleccion(self, actor, pedido_id):
        try:
            #obtiene usuario por carrito y verifica que su rol sea cliente
            usuario = self.carritos._usuario(actor) 
            if usuario.rol != 'cliente': raise PermissionError('Solo el propietario puede consultar sus códigos.')
            
            #obtiene pedido y si no lo encuentra lo indica
            pedido = self.db.query(m.OrdenPedidoModel).filter_by(id=pedido_id, registro_usuario=usuario.registro).populate_existing().with_for_update().one_or_none()
            if not pedido: raise LookupError('Pedido no encontrado.')
            
            #obtiene fecha y verifica que exista una fecha programada y que el estado del pedido no este cancelado o entregado
            ahora = datetime.now(timezone.utc)
            if not pedido.fecha_programada or pedido.estado_pedido not in {'pendiente', 'listo', 'prorroga'} or pedido.entregado_en or pedido.cancelado_en:
                raise ValueError('Los códigos de este pedido ya no están disponibles.')
            
            #verifica que el plazo aun exista
            if pedido.limite_prorroga and ahora >= pedido.limite_prorroga:
                raise ValueError('El plazo de recolección ya venció.')
            
            self._asegurar_credenciales(pedido)
            datos = self.credenciales.revelar(pedido.recoleccion_cifrada, pedido.id)
            resultado = {**datos, 'valido': recoleccion_vigente(pedido, ahora)}
            
            self.db.commit()
            return resultado
        except Exception:
            self.db.rollback(); raise

    def crear(self, actor, carrito_id, revision, fecha):
        try:
            #obtiene usuario
            usuario = self.carritos._usuario(actor)
            if usuario.rol != 'cliente': raise PermissionError('Se requiere una cuenta de cliente.')

            #obtiene el carrito del usuario
            carrito = self.db.query(m.CarritoModel).filter_by(id=carrito_id, registro_usuario=actor.registro).populate_existing().with_for_update().one_or_none()
            if not carrito: raise LookupError('Carrito no encontrado.')

            #control de idempotencia
            anterior = self.db.query(m.OrdenPedidoModel).filter_by(carrito_id=carrito.id).one_or_none()
            if anterior:
                if anterior.fecha_programada != fecha: raise ValueError('El carrito ya originó otro pedido.')
                return self._confirmar(anterior)
            
            if not carrito.estado: raise ValueError('El carrito ya está cerrado.')
            if self.db.query(m.IntentoCheckoutModel).filter_by(carrito_id=carrito.id,pedido_id=None).filter(m.IntentoCheckoutModel.estado!='cancelado').first():
                raise ValueError('El carrito tiene un pago en curso; consulta su resultado.')
            #revisa los items del carrito
            items = self.carritos._items(carrito)
            if not items: raise ValueError('El carrito está vacío.')

            #obtiene productos
            productos = self.carritos._productos([i.producto_id for i in items], bloquear=True)
            
            vista = self.carritos._publico(carrito, items, productos)
            no_disponibles = [{'id': p.id, 'nombre': p.nombre, 'estado': estado_disponibilidad(p.stock_fisico - p.stock_reservado, p.stock_referencia)}
                for p, activa in productos.values() if estado_disponibilidad(p.stock_fisico - p.stock_reservado, p.stock_referencia) != 'disponible']
            if no_disponibles: raise ProductosNoDisponibles(no_disponibles)
            if vista['revision'] != revision: raise ValueError('El carrito o los precios cambiaron. Revisa el resumen.')
            
            for i in items:
                p, activa = productos[i.producto_id]
                validar_existencias(SimpleNamespace(activo=p.activo, categoria_activa=activa, stock_fisico=p.stock_fisico, stock_reservado=p.stock_reservado, nombre=p.nombre), i.cantidad)
                if p.stock_fisico - p.stock_reservado < p.stock_referencia:
                    raise ValueError(f'El stock disponible de {p.nombre} está por debajo del stock de referencia y no permite nuevos pedidos.')
            
            fecha = validar_fecha(fecha)
            franja = ReservarFranja(Franjas(self.db, confirmar=False)).ejecutar(fecha)
            
            pedido = m.OrdenPedidoModel(registro_usuario=actor.registro,carrito_id=carrito.id,franja_id=franja.id,fecha_programada=fecha,
                metodo_pago='fisico',
                total=total_carrito(vista['items']),estado_pedido='pendiente',estado_pago='pendiente',clave_idempotencia=f'cliente:carrito:{carrito.id}')
            self.db.add(pedido); self.db.flush()
            self._asegurar_credenciales(pedido)

            #creacion de detalles del pedido
            for i in items:
                p, _ = productos[i.producto_id]
                self.db.add(m.DetallePedidoModel(orden_pedido_id=pedido.id,producto_id=p.id,cantidad=i.cantidad,precio_unitario=p.precio,nombre_producto=p.nombre,activo=True,listo=False))
                p.stock_reservado += i.cantidad
                p.stock_disponible = p.stock_fisico - p.stock_reservado
                self._movimiento(pedido, p.id, actor.registro, 0, i.cantidad, 'reserva_pedido')
                i.activo = False

            #se desactiva el carrito
            carrito.estado = False

            #se registrar movimiento en el historial
            self._historial(pedido, actor, 'creado')
            encolar_pedido_creado(self.db, pedido)
            # Ordenar las secuencias de avisos por commit evita saltos al reconocer una lectura.
            registrar_aviso_pedido(self.db, pedido, 'nuevo')
            return self._confirmar(pedido, emitir_cambio=False)
        except Exception:
            self.db.rollback(); raise

    def _pedido(self, actor, pedido_id):
        self.carritos._usuario(actor, personal=True)
        pedido = self.db.query(m.OrdenPedidoModel).filter_by(id=pedido_id).populate_existing().with_for_update().one_or_none()
        
        if not pedido: raise LookupError('Pedido no encontrado.')
        return pedido

    def _detalles(self, pedido):
        return self.db.query(m.DetallePedidoModel).filter_by(orden_pedido_id=pedido.id,activo=True).order_by(m.DetallePedidoModel.id).all()

    #peermite marcar como listo los productos de pedido y después el pedido completo
    def preparar(self, actor, pedido_id, detalle_id=None):
        try:
            p = self._pedido(actor, pedido_id)
            if p.estado_pedido == 'listo' or (p.estado_pedido == 'prorroga' and p.listo_en and detalle_id is None):
                self._asegurar_credenciales(p)
                return self._confirmar(p)
            
            if p.estado_pedido not in {'pendiente', 'prorroga'}: raise ValueError('Solo los pedidos pendientes pueden prepararse.')
            self._asegurar_credenciales(p)
            detalles = self._detalles(p)
            if detalle_id is not None:
                d = next((d for d in detalles if d.id == detalle_id), None)
                if not d: raise LookupError('El producto no pertenece a este pedido.')
                if not d.listo:
                    d.listo = True
                    self._historial(p, actor, f'detalle_listo:{d.id}')
            else:
                if not detalles or not all(d.listo for d in detalles): raise ValueError('Marca todos los productos como listos antes de marcar el pedido.')
                p.estado_pedido = 'prorroga' if p.estado_pedido == 'prorroga' else 'listo'; p.listo_en = datetime.now(timezone.utc)
                # Conservar el plazo del flujo existente: desde la programación o la preparación, lo que ocurra después.
                if p.estado_pedido != 'prorroga':
                    fecha = max(p.listo_en, p.fecha_programada)
                    p.limite_retiro, p.limite_prorroga = limites_recoleccion(fecha)

                self._historial(p, actor, 'listo')
                encolar_correo(self.db, p, p.listo_en)
                self.db.execute(text('SELECT pg_advisory_xact_lock(-994811)'))
                self.db.add(m.AvisoPedidoListoModel(pedido_id=p.id, registro_usuario=p.registro_usuario, visto=False))
            return self._confirmar(p)
        except Exception:
            self.db.rollback(); raise

    # Un intento fallido solo confirma su contador; stock y pago cambian tras identificar al cliente.
    def _identificar(self, pedido, tipo, valor, ahora):
        if pedido.recoleccion_bloqueada_hasta:
            if pedido.recoleccion_bloqueada_hasta > ahora:
                raise IntentosRecoleccionExcedidos(pedido.recoleccion_bloqueada_hasta)
            pedido.intentos_recoleccion = 0
            pedido.recoleccion_bloqueada_hasta = None

        usuario = self.db.get(m.UsuarioModel, pedido.registro_usuario) if tipo == 'password' else None
        valido = self.credenciales.verificar(pedido.id, tipo, valor, pedido.token_recoleccion_hash,
            pedido.codigo_recoleccion_hash, usuario.password_hash if usuario else None)
        if not valido:
            pedido.intentos_recoleccion += 1
            if pedido.intentos_recoleccion >= 10:
                pedido.recoleccion_bloqueada_hasta = ahora + timedelta(minutes=10)
            hasta = pedido.recoleccion_bloqueada_hasta
            self.db.commit()
            if hasta: raise IntentosRecoleccionExcedidos(hasta)
            raise ValueError('No se pudo validar la identificación de este pedido.')

    def entregar(self, actor, pedido_id, metodo, identificacion, credencial):
        try:
            p = self._pedido(actor, pedido_id)
            verificar_sin_pago_en_curso(self.db, p)
            ahora = datetime.now(timezone.utc)
            
            if not recoleccion_vigente(p, ahora): raise ValueError('Solo se entrega un pedido listo y dentro de su plazo de recolección.')
            if p.metodo_pago == 'virtual':
                if p.estado_pago!='finalizado' or metodo!='mercadopago': raise ValueError('El pago en línea no está confirmado.')
            elif metodo not in METODOS_MOSTRADOR: raise ValueError('Selecciona efectivo o tarjeta.')
            self._identificar(p, identificacion, credencial, ahora)

            #corrobora que los productos esten listos
            detalles = self._detalles(p)
            if not detalles or not all(d.listo for d in detalles): raise ValueError('Hay productos que aún no están listos.')
            productos = self.carritos._productos([d.producto_id for d in detalles], bloquear=True)

            #cambios en inventario y existencias
            for d in detalles:
                producto, _ = productos[d.producto_id]
                if producto.stock_reservado < d.cantidad or producto.stock_fisico < d.cantidad: raise ValueError('Las reservas del pedido requieren revisión.')
                producto.stock_fisico -= d.cantidad;
                producto.stock_reservado -= d.cantidad
                producto.stock_disponible = producto.stock_fisico - producto.stock_reservado
                producto.porcentaje_escasez = porcentaje_referencia(producto.stock_referencia,producto.stock_fisico)
                self._movimiento(p, producto.id, actor.registro, -d.cantidad,-d.cantidad,'entrega_pedido')

            #registra pago, entrega e historial
            p.estado_pedido='finalizado'; 
            p.estado_pago='finalizado';
            if p.metodo_pago != 'virtual': p.metodo_pago=METODOS_MOSTRADOR[metodo];
            p.entregado_en=datetime.now(timezone.utc)
            p.token_recoleccion_hash = p.codigo_recoleccion_hash = p.recoleccion_cifrada = None
            p.intentos_recoleccion = 0;
            p.recoleccion_bloqueada_hasta = None
            
            self._historial(p, actor, 'entregado')
            return self._confirmar(p)
        except Exception:
            self.db.rollback(); raise

    def _movimiento(self, pedido, producto, actor, fisico, reservado, tipo):
        self.db.add(m.MovimientoInventarioModel(producto_id=producto,pedido_id=pedido.id,responsable_registro=actor,tipo=tipo,
            delta_fisico=fisico,delta_reservado=reservado,motivo=tipo.replace('_',' '),clave_operacion=f'{tipo}:{pedido.id}:{producto}'))

    def _historial(self, pedido, actor, tipo):
        ciclo = ':reprogramado' if pedido.reprogramado_en else ''
        self.db.add(m.HistorialPedidoModel(orden_pedido_id=pedido.id,usuario_id=actor.registro,tipo_evento=tipo,
            clave_evento=f'{pedido.id}:{tipo}{ciclo}',activo=True))

    def _confirmar(self, pedido, emitir_cambio=True):
        self.db.flush()
        resultado={'id':pedido.id,'total':str(pedido.total),'estado_pedido':pedido.estado_pedido,'fecha_programada':pedido.fecha_programada}
        
        if emitir_cambio: notificar_pedidos(self.db, registro=pedido.registro_usuario)
        self.db.commit()
        return resultado
