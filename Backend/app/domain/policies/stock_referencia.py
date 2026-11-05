from decimal import Decimal

# Umbral en unidades, independiente de las entradas y salidas posteriores.
def validar_referencia(referencia, fisico):
    if type(referencia) is not int or referencia < 0 or (fisico > 0 and referencia >= fisico) or (fisico == 0 and referencia != 0):
        raise ValueError('El stock de referencia debe ser un entero no negativo menor al stock físico; si este es cero, usa cero.')
    return referencia


def porcentaje_referencia(referencia, fisico):
    # Sin existencias el cociente no está definido; se representa como cero.
    return (Decimal(referencia) * 100 / fisico).quantize(Decimal('0.01')) if fisico else Decimal('0.00')
