# Política de negocio compartida por las entradas HTTP y los casos de uso del catálogo.
def autorizar_gestion_catalogo(rol: str) -> None:
    if rol not in ("trabajador", "administrador"):
        raise PermissionError("Solo el personal puede administrar categorías y productos.")
