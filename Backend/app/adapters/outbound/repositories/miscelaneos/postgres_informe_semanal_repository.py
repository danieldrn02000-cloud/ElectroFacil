from sqlalchemy import and_, or_, case, distinct, func
from app.infrastructure.database import models as m
from app.domain.ports.miscelaneos.informe_semanal_repository import InformeSemanalRepository
from app.domain.policies.informe_semanal import moneda
from app.domain.policies.horarios_recoleccion import ZONA


class PostgresInformeSemanalRepository(InformeSemanalRepository):
    def __init__(self, db): self.db = db

    def obtener(self, periodo):
        p, d, producto, categoria = m.OrdenPedidoModel, m.DetallePedidoModel, m.ProductoModel, m.CategoriaModel
        series = {}
        # Una agregación por evento. No unir detalles aquí: multiplicaría pedidos e ingresos.
        for tipo, columna in [('entregados', p.entregado_en), ('realizados', p.creado_en), ('cancelados', p.cancelado_en)]:
            fecha = func.date(func.timezone(str(ZONA), columna))
            consulta = self.db.query(fecha.label('fecha'), func.count(p.id).label('cantidad'), func.coalesce(func.sum(p.total), 0).label('importe')).filter(
                columna >= periodo.anterior_desde, columna < periodo.hasta)
            if tipo == 'entregados': consulta = consulta.filter(p.estado_pedido.in_(['finalizado', 'mostrador']))
            filas = consulta.group_by(fecha).order_by(fecha).all()
            series[tipo] = [{'fecha': f.fecha, 'cantidad': f.cantidad, 'importe': f.importe} for f in filas]
        entrega = and_(p.entregado_en >= periodo.desde, p.entregado_en < periodo.hasta, p.estado_pedido.in_(['finalizado', 'mostrador']))
        creado = and_(p.creado_en >= periodo.desde, p.creado_en < periodo.hasta)
        # Agregar solo los detalles de pedidos del periodo antes de unir todas las categorías.
        # La fecha indexada acota la historia; las categorías nuevas se conservan con LEFT JOIN.
        agregado = (self.db.query(producto.categoria_id.label('categoria_id'),
            func.count(distinct(case((entrega, p.id)))).label('entregados'),
            func.count(distinct(case((creado, p.id)))).label('realizados'),
            func.coalesce(func.sum(case((entrega, d.cantidad), else_=0)), 0).label('unidades_entregadas'),
            func.coalesce(func.sum(case((creado, d.cantidad), else_=0)), 0).label('unidades_realizadas'),
            func.coalesce(func.sum(case((entrega, d.cantidad * d.precio_unitario), else_=0)), 0).label('ingresos'))
            .select_from(p).join(d, and_(d.orden_pedido_id == p.id, d.activo.is_(True)))
            .join(producto, producto.id == d.producto_id).filter(or_(entrega, creado))
            .group_by(producto.categoria_id).subquery())
        filas = (self.db.query(categoria.id, categoria.nombre, categoria.activa,
            *[func.coalesce(agregado.c[campo], 0).label(campo) for campo in
              ('entregados','realizados','unidades_entregadas','unidades_realizadas','ingresos')])
            .outerjoin(agregado, agregado.c.categoria_id == categoria.id).all())
        # Existencias independientes de los detalles vendidos, para no multiplicar productos.
        disponible = producto.stock_fisico - producto.stock_reservado
        existencias = {f.categoria_id: f for f in self.db.query(producto.categoria_id,
            func.sum(case((disponible <= 0, 1), else_=0)).label('agotados'),
            func.sum(case((and_(disponible > 0, disponible < producto.stock_referencia), 1), else_=0)).label('escasos'))
            .filter(producto.activo.is_(True)).group_by(producto.categoria_id).all()}
        categorias = []
        for f in filas:
            stock = existencias.get(f.id)
            categorias.append({'id': f.id, 'nombre': f.nombre, 'activa': f.activa, 'entregados': f.entregados,
                'realizados': f.realizados, 'unidades_entregadas': int(f.unidades_entregadas), 'unidades_realizadas': int(f.unidades_realizadas),
                'ingresos': moneda(f.ingresos), 'agotados': int(stock.agotados) if stock else 0, 'escasos': int(stock.escasos) if stock else 0})
        categorias.sort(key=lambda c: (-c['entregados'], -c['unidades_entregadas'], -c['realizados'], c['nombre'].casefold(), c['id']))
        hora = func.extract('hour', func.timezone(str(ZONA), p.entregado_en))
        horas = self.db.query(hora.label('hora'), func.count(p.id).label('cantidad')).filter(entrega).group_by(hora).all()
        maximo = max((f.cantidad for f in horas), default=0)
        pico = {'horas': sorted(int(f.hora) for f in horas if f.cantidad == maximo), 'ventas': maximo} if maximo else None
        return {'series': series, 'categorias': categorias, 'hora_pico': pico}
