// Lista cerrada: nunca imprimir el Error completo, request, cookies o la respuesta financiera.
export function diagnosticoCheckout(operacion, error) {
  const d = error.diagnostico ?? {};
  const codigo = (v) =>
    typeof v === "string" && /^[a-zA-Z0-9_.:-]{1,100}$/.test(v) ? v : undefined;
  const detallesPermitidos = new Set([
    "Falta MP_ACCESS_TOKEN.",
    "Falta MP_COLLECTOR_ID.",
    "Falta MP_WEBHOOK_SECRET.",
    "Falta REGISTRATION_CODE_SECRET.",
    "MP_FRONTEND_URL o MP_WEBHOOK_URL no usan HTTPS.",
    "MP_FRONTEND_URL y MP_WEBHOOK_URL requieren HTTPS.",
    "Revisar ambiente, referencia, moneda, receptor e importe del pago; no se creó el pedido.",
  ]);
  return {
    operacion,
    estadoHttp: error.status ?? null,
    codigo:
      codigo(d.codigo) ??
      (error.status ? "CHECKOUT_HTTP_ERROR" : "CHECKOUT_NETWORK_ERROR"),
    reintentable:
      typeof d.reintentable === "boolean" ? d.reintentable : undefined,
    diferencias: Array.isArray(d.diferencias)
      ? d.diferencias
          .filter((x) =>
            [
              "live_mode",
              "external_reference",
              "collector_id",
              "currency_id",
              "transaction_amount",
            ].includes(x?.campo),
          )
          .map((x) => ({
            campo: x.campo,
            codigo: codigo(x.codigo),
            esperado: valorComparacion(x.campo, x.esperado),
            recibido: valorComparacion(x.campo, x.recibido),
          }))
      : [],
    referencia: codigo(d.referencia),
    operacionProveedor: codigo(d.operacion),
    estadoProveedor: d.http_status,
    errorProveedor: codigo(d.mp_error),
    causas: Array.isArray(d.causas)
      ? d.causas.map(String).map(codigo).filter(Boolean)
      : [],
    campos: Array.isArray(d.campos) ? d.campos.map(codigo).filter(Boolean) : [],
    requestIdProveedor: codigo(d.request_id_proveedor),
    excepcion: codigo(d.excepcion),
    detalle: detallesPermitidos.has(d.detalle) ? d.detalle : undefined,
  };
}

function valorComparacion(campo, valor) {
  if (valor === null) return null;
  if (campo === "live_mode")
    return typeof valor === "boolean" ? valor : undefined;
  if (typeof valor !== "string") return undefined;
  const patron =
    campo === "collector_id"
      ? /^\d{1,20}$/
      : campo === "currency_id"
        ? /^[A-Za-z]{3}$/
        : campo === "transaction_amount"
          ? /^-?\d{1,20}(\.\d{1,10})?$/
          : /^[a-fA-F0-9-]{36}$/;
  return patron.test(valor) ? valor : undefined;
}
