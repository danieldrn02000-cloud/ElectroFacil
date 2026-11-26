from sqlalchemy.engine import make_url


def normalizar_url_conexion(valor):
    """Railway entrega postgresql://; este proyecto utiliza el controlador psycopg 3."""
    url = make_url(valor)
    if url.drivername in {"postgres", "postgresql"}:
        url = url.set(drivername="postgresql+psycopg")
    return url.render_as_string(hide_password=False)
