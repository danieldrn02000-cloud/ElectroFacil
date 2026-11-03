# Regla compartida por cambio y recuperación; no depende del formulario del navegador.
def validar_contrasena(password: str) -> None:
    if not 8 <= len(password) <= 128 or not any(c.isalpha() for c in password) or not any(c in "0123456789" for c in password):
        raise ValueError("La contraseña requiere de 8 a 128 caracteres, al menos una letra y un número.")
