"""Comprobación de origen previa a las escrituras, incluidas las de autenticación."""
from urllib.parse import urlsplit

from starlette.responses import JSONResponse


def normalizar_origen(valor):
    if not valor or any(c.isspace() for c in valor):
        raise ValueError("Origen inválido.")
    url = urlsplit(valor)
    if (url.scheme not in {"https", "http"} or not url.hostname or url.username is not None
            or url.password is not None or url.path not in {"", "/"} or url.query or url.fragment
            or "*" in url.netloc or url.netloc.endswith(":")):
        raise ValueError("Origen inválido.")
    host = url.hostname.lower()
    if ":" in host:
        host = f"[{host}]"
    puerto = url.port
    if puerto is not None and (url.scheme, puerto) not in {("https", 443), ("http", 80)}:
        host += f":{puerto}"
    return f"{url.scheme}://{host}"


def origenes_permitidos(configuracion):
    try:
        valores = [normalizar_origen(v.strip()) for v in configuracion.split(",") if v.strip()]
        if not valores:
            raise ValueError()
        return list(dict.fromkeys(valores))
    except ValueError:
        raise RuntimeError("Configura CORS_ORIGINS con los orígenes completos permitidos, sin rutas ni comodines.") from None


class ComprobarOrigen:
    def __init__(self, app, permitidos):
        self.app = app
        self.permitidos = frozenset(permitidos)

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["method"] not in {"GET", "HEAD", "OPTIONS"}:
            # Al montar /api, ASGI conserva el path completo y añade root_path.
            ruta = scope["path"]
            raiz = scope.get("root_path", "")
            if raiz and ruta.startswith(raiz + "/"):
                ruta = ruta[len(raiz):]
            # Única excepción: la firma y la consulta privada autentican a Mercado Pago.
            webhook = scope["method"] == "POST" and ruta == "/checkout/webhook"
            if not webhook:
                valores = [v.decode("latin-1") for k, v in scope["headers"] if k.lower() == b"origin"]
                try:
                    valido = len(valores) == 1 and normalizar_origen(valores[0]) in self.permitidos
                except ValueError:
                    valido = False
                if not valido:
                    respuesta = JSONResponse(
                        {"detail": "El origen de la solicitud no está permitido. Abre la aplicación desde su dirección oficial."},
                        status_code=403, headers={"Cache-Control": "no-store"},
                    )
                    await respuesta(scope, receive, send)
                    return
        await self.app(scope, receive, send)
