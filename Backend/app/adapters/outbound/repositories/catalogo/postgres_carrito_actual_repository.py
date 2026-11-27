from app.domain.policies.stock_referencia import porcentaje_referencia
from types import SimpleNamespace
from app.domain.policies.disponibilidad_producto import estado_disponibilidad, validar_para_carrito
from app.adapters.outbound.eventos.postgres_notificaciones import notificar_pedidos

from app.domain.ports.catalogo.carrito_actual_repository import CarritoActualRepository
from app.domain.policies.carrito_y_mostrador import revision_carrito, total_carrito, validar_existencias
from app.domain.policies.pago_checkout import MINIMO_PAGO_EN_LINEA, comision_mercado_pago
from app.infrastructure.database import models as m


# Usuario → carrito → productos ordenados. Todas las escrituras del carrito usan ese orden de bloqueo.
class PostgresCarritoActualRepository(CarritoActualRepository):
    def __init__(self, db): self.db = db

    #corrobora usuario activo y, si se requiere, que sea personal. Bloquea el registro del usuario.
    def _usuario(self, actor, personal=False):
        usuario = self.db.query(m.UsuarioModel).filter_by(registro=actor.registro).populate_existing().with_for_update().one_or_none()
        if not usuario or usuario.estado != 'activo':
            raise PermissionError('La cuenta ya no está activa.')
        
        if personal and usuario.rol not in {'trabajador', 'administrador'}:
            raise PermissionError('Solo el personal puede confirmar una venta en mostrador.')
        return usuario #retorna el usuario bloqueado para que la transacción no se cierre antes de tiempo

    # Recupera el carrito activo del usuario
    def _carrito(self, actor, crear=False, permitir_checkout=False):
        carrito = self.db.query(m.CarritoModel).filter_by(registro_usuario=actor.registro, estado=True).populate_existing().with_for_update().one_or_none()

        #si no existe carrito, se crea uno nuevo
        if not carrito and crear:
            carrito = m.CarritoModel(registro_usuario=actor.registro, estado=True)
            self.db.add(carrito); self.db.flush()
        if carrito and not permitir_checkout and self.db.query(m.IntentoCheckoutModel).filter_by(carrito_id=carrito.id,pedido_id=None).filter(m.IntentoCheckoutModel.estado!='cancelado').first():
            raise ValueError("Este carrito tiene un pago en curso. Vuelve a la pantalla de pago.")
        return carrito

    def _items(self, carrito):
        if not carrito: return []
        return self.db.query(m.ItemCarritoModel).filter_by(carrito_id=carrito.id, activo=True).populate_existing().order_by(m.ItemCarritoModel.id).all()

    #consulta el producto y la categoría de una lista de ids. Si bloquear=True, bloquea los productos para escritura.
    def _productos(self, ids, bloquear=False):
        consulta = self.db.query(m.ProductoModel, m.CategoriaModel.activa).join(m.CategoriaModel, m.ProductoModel.categoria_id == m.CategoriaModel.id).filter(m.ProductoModel.id.in_(ids)).order_by(m.ProductoModel.id).populate_existing()
        
        if bloquear: consulta = consulta.with_for_update(of=m.ProductoModel)
        return {p.id: (p, activa) for p, activa in consulta.all()}

    def _publico(self, carrito, items, productos):
        filas = []
        
        for item in items:
            p, activa = productos[item.producto_id]
            filas.append({'id': item.id, 'carrito_id': item.carrito_id, 'producto_id': item.producto_id,
                            'cantidad': item.cantidad, 'activo': item.activo, 'producto': {
                            'id': p.id, 'nombre': p.nombre, 'precio': str(p.precio), 'imagen_url': p.imagen_url,
                            'stock_disponible': p.stock_fisico - p.stock_reservado, 'stock_referencia': p.stock_referencia,
                            'estado': estado_disponibilidad(p.stock_fisico - p.stock_reservado, p.stock_referencia), 'activo': p.activo,
                            'categoria_activa': activa, 'categoria_id': p.categoria_id, 'valor': p.valor}})
        
        subtotal = total_carrito(filas)
        comision = comision_mercado_pago(subtotal) if subtotal >= MINIMO_PAGO_EN_LINEA else None
        return {'carrito': {'id': carrito.id, 'estado': carrito.estado, 'registro_usuario': carrito.registro_usuario} if carrito else None,
                'items': filas, 'total': str(subtotal), 'revision': revision_carrito(carrito.id if carrito else None, filas),
                'pago_en_linea': {'minimo': str(MINIMO_PAGO_EN_LINEA),
                                  'comision': str(comision) if comision is not None else None,
                                  'total': str(subtotal + comision) if comision is not None else None}}

    def _vista(self, carrito):
        items = self._items(carrito)
        resultado=self._publico(carrito, items, self._productos([i.producto_id for i in items]))
        intento=self.db.query(m.IntentoCheckoutModel).filter_by(carrito_id=carrito.id,pedido_id=None).filter(m.IntentoCheckoutModel.estado!='cancelado').first() if carrito else None
        if intento: resultado['carrito']['checkout_id']=intento.id
        return resultado

    # Recupera el carrito activo del usuario, sus articulos, total y revision. No bloquea nada, solo lee.
    def obtener(self, actor):
        try:
            self._usuario(actor)
            resultado = self._vista(self._carrito(actor, permitir_checkout=True))
            self.db.commit()
            return resultado
        except Exception:
            self.db.rollback(); raise

    #añade un producto activo o incremente la cantidad de un producto activo en el carrito. Bloquea el carrito y el producto.
    def agregar(self, actor, producto_id, cantidad):
        try:
            usuario = self._usuario(actor)
            carrito = self._carrito(actor, crear=True)
            producto = self._productos([producto_id], bloquear=True).get(producto_id)
            if not producto: raise LookupError('Producto no encontrado.')
            
            p, activa = producto
            validar_para_carrito(p, cliente=usuario.rol == 'cliente')
            item = self.db.query(m.ItemCarritoModel).filter_by(carrito_id=carrito.id, producto_id=producto_id).one_or_none()
            nueva = cantidad + (item.cantidad if item and item.activo else 0)
            validar_existencias(SimpleNamespace(**{'activo': p.activo, 'categoria_activa': activa, 'stock_fisico': p.stock_fisico, 'stock_reservado': p.stock_reservado, 'nombre': p.nombre}), nueva)

            #si no item lo crea, si existe lo actualiza. Si estaba inactivo, lo reactiva.
            if not item:
                item = m.ItemCarritoModel(carrito_id=carrito.id, producto_id=producto_id, cantidad=nueva, activo=True); self.db.add(item)
            else: item.cantidad, item.activo = nueva, True
            self.db.flush(); resultado = self._vista(carrito); self.db.commit(); return resultado
        except Exception:
            self.db.rollback(); raise

    def _item_propio(self, carrito, item_id):
        item = self.db.query(m.ItemCarritoModel).filter_by(id=item_id, carrito_id=carrito.id if carrito else None, activo=True).populate_existing().one_or_none()
        if not item: raise LookupError('El artículo no pertenece a tu carrito activo.')
        return item

    #modifica la cantidad de un item del carrito
    def cambiar(self, actor, item_id, delta):
        try:
            usuario = self._usuario(actor); carrito = self._carrito(actor); item = self._item_propio(carrito, item_id)
            p, activa = self._productos([item.producto_id], bloquear=True)[item.producto_id]
            if delta > 0: validar_para_carrito(p, cliente=usuario.rol == 'cliente')
            nueva = item.cantidad + delta
            
            validar_existencias(SimpleNamespace(activo=p.activo, categoria_activa=activa, stock_fisico=p.stock_fisico, stock_reservado=p.stock_reservado, nombre=p.nombre), nueva)
            item.cantidad = nueva
            self.db.flush(); resultado = self._vista(carrito); self.db.commit(); return resultado
        except Exception:
            self.db.rollback(); raise

    #Desactiva el articulo, conservando el registro en la base
    def quitar(self, actor, item_id):
        try:
            self._usuario(actor); carrito = self._carrito(actor); item = self._item_propio(carrito, item_id)
            item.activo = False
            self.db.flush(); resultado = self._vista(carrito); self.db.commit(); return resultado
        except Exception:
            self.db.rollback(); raise

    def _pedido_publico(self, pedido):
        return {'id': pedido.id, 'carrito_id': pedido.carrito_id, 'total': str(pedido.total), 'metodo_pago': pedido.metodo_pago,
                'estado_pedido': pedido.estado_pedido, 'estado_pago': pedido.estado_pago, 'entregado_en': pedido.entregado_en}

    # Carrito cerrado y clave derivada del carrito hacen idempotente una repetición de confirmación.
    def vender_mostrador(self, actor, carrito_id, revision, metodo, ahora):
        try:
            self._usuario(actor, personal=True)
            carrito = self.db.query(m.CarritoModel).filter_by(id=carrito_id, registro_usuario=actor.registro).populate_existing().with_for_update().one_or_none()
            
            if not carrito: raise LookupError('Carrito no encontrado.')
            anterior = self.db.query(m.OrdenPedidoModel).filter_by(carrito_id=carrito_id).one_or_none()
            
            if anterior:
                if anterior.metodo_pago != metodo: raise ValueError('Este carrito ya se vendió con otro método de pago.')
                resultado = self._pedido_publico(anterior); self.db.commit(); return resultado
            
            if not carrito.estado: raise ValueError('El carrito ya está cerrado.')
            items = self._items(carrito)
            
            if not items: raise ValueError('El carrito está vacío.')
            productos = self._productos([i.producto_id for i in items], bloquear=True)
            vista = self._publico(carrito, items, productos)
            
            if vista['revision'] != revision: raise ValueError('El carrito o sus precios cambiaron. Revisa el resumen antes de confirmar otra vez.')
            for item in items:
                p, activa = productos[item.producto_id]
                validar_para_carrito(p, cliente=False)
                validar_existencias(SimpleNamespace(activo=p.activo, categoria_activa=activa, stock_fisico=p.stock_fisico, stock_reservado=p.stock_reservado, nombre=p.nombre), item.cantidad)
            
            pedido = m.OrdenPedidoModel(registro_usuario=actor.registro, carrito_id=carrito.id, franja_id=None,
                metodo_pago=metodo, total=total_carrito(vista['items']), estado_pago='finalizado', estado_pedido='mostrador',
                creado_en=ahora, entregado_en=ahora, listo_en=ahora, clave_idempotencia=f'mostrador:carrito:{carrito.id}')
            
            self.db.add(pedido); self.db.flush()
            for item in items:
                p, activa = productos[item.producto_id]
                self.db.add(m.DetallePedidoModel(orden_pedido_id=pedido.id, producto_id=p.id, cantidad=item.cantidad,
                                                precio_unitario=p.precio, nombre_producto=p.nombre, activo=True, listo=True))
                
                p.stock_fisico -= item.cantidad
                p.stock_disponible = p.stock_fisico - p.stock_reservado
                p.porcentaje_escasez = porcentaje_referencia(p.stock_referencia, p.stock_fisico)
                self.db.add(m.MovimientoInventarioModel(producto_id=p.id, tipo='venta_mostrador', delta_fisico=-item.cantidad,
                    delta_reservado=0, motivo='Venta entregada en mostrador', responsable_registro=actor.registro,
                    pedido_id=pedido.id, clave_operacion=f'venta-mostrador:{pedido.id}:{p.id}', creado_en=ahora))
                item.activo = False
            
            self.db.add(m.HistorialPedidoModel(orden_pedido_id=pedido.id, tipo_evento='entregado_mostrador', usuario_id=actor.registro,
                                            clave_evento=f'mostrador:entregado:{pedido.id}', creado_en=ahora, activo=True))
            carrito.estado = False
            self.db.flush(); resultado = self._pedido_publico(pedido)
            notificar_pedidos(self.db, registro=pedido.registro_usuario)
            self.db.commit(); return resultado
        
        except Exception:
            self.db.rollback(); raise

    def franjas_no_disponibles(self):
        from app.domain.policies.horarios_recoleccion import ZONA
        from sqlalchemy import or_
        filas = self.db.query(m.FranjaRecoleccionModel).filter(or_(m.FranjaRecoleccionModel.cupo >= 5, m.FranjaRecoleccionModel.activo.is_(False))).all()
        return {f.inicio.astimezone(ZONA).strftime('%Y-%m-%dT%H:%M') for f in filas}
