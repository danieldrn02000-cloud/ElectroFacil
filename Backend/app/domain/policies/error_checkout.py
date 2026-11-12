# Error público acompañado de datos de diagnóstico seleccionados, nunca del cuerpo del proveedor.
class ErrorCheckout(RuntimeError):
    def __init__(self, mensaje, diagnostico):
        super().__init__(mensaje)
        self.diagnostico=diagnostico
