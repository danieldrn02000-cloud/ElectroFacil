from app.domain.entities.pedido.orden_pedido import OrdenPedido as Entidad
from app.domain.ports.pedido.orden_pedido_repository import OrdenPedidoRepository as Repository
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

class Actualizar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, cambios: dict) -> Entidad:
        if not cambios:
            raise ValueError("Envia al menos un cambio")
        permitidos = ('estado_pedido', 'estado_pago', 'motivo_cancelacion')
        if any(campo not in permitidos for campo in cambios):
            raise ValueError("Campo no modificable")
        if any(valor is None and campo not in ['motivo_cancelacion'] for campo, valor in cambios.items()):
            raise ValueError("El campo no admite null")
        actual = self.repositorio.obtener_por_id(id)
        if actual is None:
            raise LookupError("Registro no encontrado")
        datos = vars(actual).copy()
        datos.update(cambios)
        if datos['estado_pago'] not in ('pendiente', 'rechazado', 'finalizado', 'reembolso', 'reembolso pendiente'):
            raise ValueError('Estado de pago invalido')
        transiciones = {
            'pendiente': ('listo', 'cancelado'),
            'listo': ('prorroga', 'finalizado', 'cancelado'),
            'prorroga': ('finalizado', 'cancelado'),
            'cancelado': (),
            'finalizado': (),
        }
        nuevo = datos['estado_pedido']
        if nuevo != actual.estado_pedido and nuevo not in transiciones[actual.estado_pedido]:
            raise ValueError('Transicion de pedido invalida')
        
        ahora = datetime.now(ZoneInfo('America/Mexico_City')).replace(second=0, microsecond=0)
        if actual.estado_pago == 'finalizado' and datos['estado_pago'] in ('pendiente', 'rechazado'):
            raise ValueError('Un pago finalizado no puede volver a pendiente o rechazado')
        if actual.estado_pedido == 'prorroga' and actual.estado_pago != 'finalizado' and datos['estado_pago'] == 'finalizado' and actual.metodo_pago != 'fisico':
            raise ValueError('En prorroga solo se paga fisicamente')
        
        if nuevo == 'listo' and actual.estado_pedido != 'listo':
            if actual.listo_en is None:
                datos['listo_en'] = ahora
                retiro = ahora + timedelta(days=1)
                while retiro.weekday() >= 5:
                    retiro += timedelta(days=1)
                prorroga = retiro + timedelta(days=1)
                while prorroga.weekday() >= 5:
                    prorroga += timedelta(days=1)
                datos['limite_retiro'] = retiro
                datos['limite_prorroga'] = prorroga

        if nuevo == 'prorroga' and actual.estado_pedido != 'prorroga':
            if actual.limite_retiro is None or ahora < actual.limite_retiro.replace(tzinfo=actual.limite_retiro.tzinfo or ZoneInfo('America/Mexico_City')):
                raise ValueError('Aun no vence el plazo de retiro')
            
        if nuevo == 'finalizado':
            if datos['estado_pago'] != 'finalizado':
                raise ValueError('El pedido debe estar pagado para entregarlo')
            if actual.entregado_en is None:
                datos['entregado_en'] = ahora
                
        if nuevo == 'cancelado':
            if not datos['motivo_cancelacion'] or not datos['motivo_cancelacion'].strip():
                raise ValueError('Motivo de cancelacion requerido')
            if datos['estado_pago'] == 'finalizado':
                datos['estado_pago'] = 'reembolso pendiente'
            if actual.cancelado_en is None:
                datos['cancelado_en'] = ahora
        entidad = Entidad(**datos)
        return self.repositorio.actualizar(entidad, id)
