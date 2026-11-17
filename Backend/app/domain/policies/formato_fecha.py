from zoneinfo import ZoneInfo

DIAS = ('Lun.', 'Mar.', 'Mie.', 'Jue.', 'Vie.', 'Sab.', 'Dom.')


def formatear_fecha(fecha):
    local = fecha.astimezone(ZoneInfo('America/Mexico_City'))
    return f'{DIAS[local.weekday()]} {local:%d/%m/%Y %H:%M}'
