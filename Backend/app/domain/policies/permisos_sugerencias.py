# Reglas del módulo independientes de HTTP y de la persistencia.
def autorizar_envio_sugerencia(rol: str) -> None:
    if rol != "cliente":
        raise PermissionError("Solo los clientes pueden enviar sugerencias.")


def autorizar_lectura_sugerencias(rol: str) -> None:
    if rol != "administrador":
        raise PermissionError("Solo el administrador puede consultar las sugerencias.")


def normalizar_opinion(opinion: str) -> str:
    texto = opinion.strip()
    if not texto:
        raise ValueError("Escribe tu opinión antes de enviarla.")
    if len(texto) > 5000:
        raise ValueError("La opinión admite hasta 5000 caracteres.")
    return texto
