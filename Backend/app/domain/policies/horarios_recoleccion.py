from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo

ZONA = ZoneInfo('America/Mexico_City')

# Solo propuesta de horario: no crea pedidos, franjas persistentes ni reservas de inventario.
def horarios_recoleccion(ahora=None):
    ahora = (ahora or datetime.now(ZONA)).astimezone(ZONA) #obtiene zona horaria de la ciudad de México
    fin = ahora.date() + timedelta(days=14) #maximo 14 dias
    fechas = []
    
    for desplazamiento in range(15):
        fecha = ahora.date() + timedelta(days=desplazamiento)
        
        if fecha.weekday() >= 5: # omite sábados y domingos
            continue

        #horario de 8 am a 5 pm
        horarios = []
        inicio = datetime.combine(fecha, time(8), tzinfo=ZONA)
        cierre = datetime.combine(fecha, time(17), tzinfo=ZONA)

        while inicio + timedelta(minutes=10) <= cierre:
            # Los ejemplos excluyen exactamente diez minutos: 11:10 → primera opción 11:30.
            if inicio > ahora + timedelta(minutes=10):
                horarios.append(inicio.strftime('%H:%M')) 
            inicio += timedelta(minutes=10)

        if horarios:
            fechas.append({'fecha': fecha.isoformat(), 'horas': horarios})
    return {'zona_horaria': str(ZONA), 'ahora': ahora.isoformat(), 'hasta': fin.isoformat(), 'fechas': fechas}
