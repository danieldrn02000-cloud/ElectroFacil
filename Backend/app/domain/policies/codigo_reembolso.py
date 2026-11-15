import re
import secrets


# Código de autorización por solicitud, no un número que pueda perder sus ceros iniciales.
def generar_codigo_reembolso():
    return f'{secrets.randbelow(1_000_000):06d}'


def validar_codigo_reembolso(codigo):
    if not isinstance(codigo, str) or not re.fullmatch(r'[0-9]{6}', codigo.strip()):
        raise ValueError('Escribe el código de reembolso de seis dígitos.')
    return codigo.strip()
