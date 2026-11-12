// Lista cerrada: nunca imprimir el Error completo, request, cookies o la respuesta financiera.
export function diagnosticoCheckout(operacion, error) {
  const d=error.diagnostico ?? {};
  const codigo=(v)=>typeof v==='string' && /^[a-zA-Z0-9_.:-]{1,100}$/.test(v) ? v : undefined;
  const detallesPermitidos=new Set(['Falta MP_ACCESS_TOKEN.','Falta MP_COLLECTOR_ID.','Falta MP_WEBHOOK_SECRET.',
    'Falta REGISTRATION_CODE_SECRET.','MP_FRONTEND_URL o MP_WEBHOOK_URL no usan HTTPS.',
    'MP_FRONTEND_URL y MP_WEBHOOK_URL requieren HTTPS.','Revisar ambiente, referencia, moneda, receptor e importe del pago; no se creó el pedido.']);
  return { operacion, estadoHttp:error.status ?? null,
    codigo:codigo(d.codigo) ?? (error.status ? 'CHECKOUT_HTTP_ERROR':'CHECKOUT_NETWORK_ERROR'),
    referencia:codigo(d.referencia), operacionProveedor:codigo(d.operacion), estadoProveedor:d.http_status,
    errorProveedor:codigo(d.mp_error), causas:Array.isArray(d.causas)?d.causas.map(String).map(codigo).filter(Boolean):[],
    campos:Array.isArray(d.campos)?d.campos.map(codigo).filter(Boolean):[],
    requestIdProveedor:codigo(d.request_id_proveedor), excepcion:codigo(d.excepcion), detalle:detallesPermitidos.has(d.detalle)?d.detalle:undefined };
}
