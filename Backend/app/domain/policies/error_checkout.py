# Error público acompañado de datos de diagnóstico seleccionados, nunca del cuerpo del proveedor.
class ErrorCheckout(RuntimeError):
    def __init__(self, mensaje, diagnostico, http_status=500, reintentable=False):
        super().__init__(mensaje)
        self.diagnostico=diagnostico
        self.http_status=http_status
        self.reintentable=reintentable
