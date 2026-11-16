from zoneinfo import ZoneInfo

DIAS = ('lun.', 'mar.', 'mie.', 'jue.', 'vie.', 'sab.', 'dom.')


def formatear_fecha(fecha):
    local = fecha.astimezone(ZoneInfo('America/Mexico_City'))
    return f'{DIAS[local.weekday()]} {local:%d/%m/%Y %H:%M}'
