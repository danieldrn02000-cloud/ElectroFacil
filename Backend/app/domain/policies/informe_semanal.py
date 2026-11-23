from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from app.domain.policies.horarios_recoleccion import ZONA

DIAS = ('Lun.', 'Mar.', 'Mie.', 'Jue.', 'Vie.', 'Sab.', 'Dom.')


@dataclass(frozen=True)
class PeriodoSemanal:
    inicio: date
    fin: date
    desde: datetime
    hasta: datetime
    anterior_desde: datetime
    anterior_hasta: datetime
    generado: datetime
    en_curso: bool


def periodo_semanal(semana=None, ahora=None):
    ahora = ahora or datetime.now(timezone.utc)
    if ahora.tzinfo is None: raise ValueError('El reloj debe incluir zona horaria.')
    hoy = ahora.astimezone(ZONA).date()
    elegido = semana or hoy
    inicio = elegido - timedelta(days=elegido.weekday())
    if inicio > hoy: raise ValueError('Elige la semana actual o una anterior.')
    desde = datetime.combine(inicio, time.min, ZONA).astimezone(timezone.utc)
    fin = inicio + timedelta(days=6)
    siguiente = datetime.combine(inicio + timedelta(days=7), time.min, ZONA).astimezone(timezone.utc)
    anterior = datetime.combine(inicio - timedelta(days=7), time.min, ZONA).astimezone(timezone.utc)
    return PeriodoSemanal(inicio, fin, desde, min(siguiente, ahora), anterior, desde, ahora, inicio <= hoy <= fin)


def moneda(valor):
    return f'{Decimal(valor or 0):.2f}'


def variacion(actual, anterior):
    if not anterior: return None if actual else 0.0
    return float(((Decimal(actual) - Decimal(anterior)) * 100 / Decimal(anterior)).quantize(Decimal('0.1')))


def construir_informe(periodo, datos):
    series = datos['series']
    def resumen(inicio, fin):
        salida = {}
        for tipo in ('entregados', 'realizados', 'cancelados'):
            salida[tipo] = sum(f['cantidad'] for f in series[tipo] if inicio <= f['fecha'] <= fin)
        salida['ingresos'] = moneda(sum((f['importe'] for f in series['entregados'] if inicio <= f['fecha'] <= fin), Decimal(0)))
        salida['ticket_promedio'] = moneda(Decimal(salida['ingresos']) / salida['entregados']) if salida['entregados'] else '0.00'
        return salida
    actual = resumen(periodo.inicio, periodo.fin)
    previo_inicio = periodo.inicio - timedelta(days=7)
    anterior = resumen(previo_inicio, periodo.inicio - timedelta(days=1))
    diarios = []
    indices = {tipo: {f['fecha']: f for f in filas} for tipo, filas in series.items()}
    for i in range(7):
        fecha = periodo.inicio + timedelta(days=i)
        fila = {'fecha': fecha.isoformat(), 'dia': DIAS[i], 'laborable': i < 5}
        for tipo in ('entregados', 'realizados', 'cancelados'):
            fila[tipo] = indices[tipo].get(fecha, {}).get('cantidad', 0)
        fila['ingresos'] = moneda(indices['entregados'].get(fecha, {}).get('importe', 0))
        diarios.append(fila)
    categorias = datos['categorias']
    actual['componentes'] = sum(c['unidades_entregadas'] for c in categorias)
    def mejores(tipo):
        maximo = max((d[tipo] for d in diarios), default=0)
        return [d['dia'] for d in diarios if d[tipo] == maximo] if maximo else []
    demanda = [c for c in categorias if c['activa'] and (c['unidades_entregadas'] or c['unidades_realizadas'])]
    prioridades = sorted(demanda, key=lambda c: (-(c['agotados'] + c['escasos'] > 0), -c['unidades_entregadas'], -c['unidades_realizadas'], c['nombre'].casefold()))[:3]
    return {
        'periodo': {'inicio': periodo.inicio.isoformat(), 'fin': periodo.fin.isoformat(),
                    'anterior_inicio': previo_inicio.isoformat(), 'anterior_fin': (periodo.inicio - timedelta(days=1)).isoformat(),
                    'en_curso': periodo.en_curso, 'zona_horaria': str(ZONA), 'generado_en': periodo.generado.isoformat()},
        'resumen': actual, 'anterior': anterior,
        'comparacion': {campo: variacion(Decimal(actual[campo]), Decimal(anterior[campo])) for campo in ('entregados', 'realizados', 'cancelados', 'ingresos')},
        'dias': diarios, 'categorias': categorias,
        'hallazgos': {'dias_mas_ventas': mejores('entregados'), 'dias_mas_pedidos': mejores('realizados'),
                      'hora_pico': datos['hora_pico'], 'entregas_fin_semana': sum(d['entregados'] for d in diarios if not d['laborable']),
                      'prioridades': [c['id'] for c in prioridades]},
    }
