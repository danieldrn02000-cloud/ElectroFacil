# La baja de una categoría solo se permite cuando no tiene productos asociados.
def validar_eliminacion_categoria(tiene_productos: bool) -> None:
    if tiene_productos:
        raise ValueError("No se puede eliminar la categoría porque tiene productos asociados, incluidos productos inactivos.")
