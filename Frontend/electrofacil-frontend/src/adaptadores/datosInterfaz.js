import { partesFechaPedido, formatearFechaPedido } from "../utils/fechaPedido.js";
import { formatearFecha } from "../utils/formatearFecha.js";

// Clave local YYYY-MM-DD: el input date y la fecha mostrada usan la misma zona del navegador.
export function fechaFiltro(valor) {
  //si no hay valor regresa "" y di el valor ya esta formateado lo regresa tal cual
  if (!valor) return "";
  if (/^\d{4}-\d{2}-\d{2}$/.test(valor)) return valor;

  const fecha = new Date(valor);
  if (Number.isNaN(fecha.getTime())) return ""; //comprueba si le fecha es invalida
  //devuelve se contruye el valor que se regresa
  return `${fecha.getFullYear()}-${String(fecha.getMonth() + 1).padStart(2, "0")}-${String(fecha.getDate()).padStart(2, "0")}`;
}

// adapta un producto individual, p represnta producto
function producto(p) {
  return {
    ...p,  //copia propiedad en otro objeto
    precio: Number(p.precio),
    imagen: p.imagen_url,
    stock: p.stock_disponible,
    estado: p.estado ?? (Number(p.stock_disponible) <= 0 ? "agotado" : Number(p.stock_disponible) < Number(p.stock_referencia) ? "escaso" : "disponible"),
    valor: p.valor ?? "—",
  };
}

//transforma las colecciones y las relaciona
export function adaptarDatos(datos) {

  //los productos se adaptan e indexan por ID
  const productos = (datos.productos ?? []).map(producto);
  //se crea un colección de parejas, asi se puede buscar porProducto.get(2)
  const porProducto = new Map(productos.map((p) => [p.id, p]));

  //los detalles consrevan los datos históricos del pedido
  const detalles = (datos.detalles ?? []).map((d) => ({
    ...d,
    nombre: d.nombre_producto,
    imagen: porProducto.get(d.producto_id)?.imagen,
    subtotal: Number(d.precio_unitario) * d.cantidad,
  }));

  //transforma cada dato en un arreglo formateado de fecha
  const franjas = new Map(
    (datos.franjas ?? []).map((f) => [f.id, formatearFecha(f.inicio)]),
  );

  // cada pedido reúne su info, detalles e historial
  const pedidos = (datos.pedidos ?? []).map((p) => ({
    ...p,
    fecha: fechaFiltro(p.creado_en),
    fechaCompleta: formatearFechaPedido(p.creado_en),
    programacion: partesFechaPedido(p.fecha_programada),
    programada: p.fecha_programada ? formatearFechaPedido(p.fecha_programada) : "",
    estado: p.estado_pedido,
    pago: p.estado_pago,
    metodo: p.metodo_pago,
    total: Number(p.total),
    franja: p.franja_id == null ? "Entrega en mostrador" : franjas.get(p.franja_id) ?? String(p.franja_id),
    listo: formatearFechaPedido(p.listo_en),
    limite: formatearFechaPedido(p.limite_prorroga ?? p.limite_retiro),
    entregado: formatearFechaPedido(p.entregado_en ?? p.cancelado_en),
    detalles: detalles.filter((d) => d.orden_pedido_id === p.id),
    historial: (datos.historialPedidos ?? []).filter(
      (h) => h.orden_pedido_id === p.id,
    ),
  }));

  const pagosVirtuales = (datos.pagos ?? []).map((p) => ({
    ...p,
    clave: `virtual:${p.id}`,
    origen: 'virtual',
    metodo: 'mercadopago',
    fecha: p.aprobado_en ?? p.creado_en,
    total: Number(p.importe),
    estado: p.status ?? "Sin estado registrado",
  }));

  // Los IDs de pagos virtuales y pedidos físicos pertenecen a tablas diferentes.
  const pagosFisicos = (datos.pagosFisicos ?? []).map(p => ({...p,
    clave:`fisico:${p.id}`, origen:'fisico', fecha:p.aprobado_en, total:Number(p.importe), estado:p.status}));
  const pagos = [...pagosVirtuales, ...pagosFisicos];
  const porPago = new Map(pagosVirtuales.map((p) => [p.id, p]));
  const porPedido = new Map(pedidos.map((p) => [p.id, p]));
  const eventosPago = (datos.eventosPago ?? []).filter((e) => e.accion !== 'checkout_iniciado').map((e) => ({
    ...e,
    clave: `evento:${e.id}`,
    origen: 'virtual',
    metodo: 'mercadopago',
    fecha: e.registrado_en,
    estado: e.status,
    total: e.importe != null ? Number(e.importe) : porPago.get(e.pago_id)?.total,
    pedido_id: porPago.get(e.pago_id)?.pedido_id,
  }));
  eventosPago.push(...pagosFisicos.map(p => ({...p, clave:`evento-fisico:${p.id}`,
    accion:'Pago en mostrador confirmado', registrado_en:p.fecha, pago_id:null})));
  const ahora = new Date();
  const sesiones = (datos.sesiones ?? []).map((s) => ({
    ...s,
    estadoSesion: s.revocado_en
      ? "Revocada"
      : new Date(s.expira_en) <= ahora
        ? "Vencida"
        : "Vigente",
  }));

  const usuarios = (datos.usuarios ?? []).map((u) => {
    const recientes = sesiones
      .filter((s) => s.usuario_registro === u.registro)
      .sort(
        (a, b) => new Date(b.creado_en) - new Date(a.creado_en) || b.id - a.id,
      );
    const s =
      recientes.find((s) => !s.revocado_en && new Date(s.expira_en) > ahora) ??
      recientes[0];
    return {
      ...u,
      id: u.registro,
      cuenta_creada_en: u.creado_en,
      sesion_id: s?.id,
      sesion_creada_en: s?.creado_en,
      tipo_sesion: s?.tipo_sesion,
      ultima_actividad_en: s?.ultima_actividad_en,
      expira_en: s?.expira_en,
    };
  });

  // El movimiento solo guarda deltas: no inventar stock anterior o posterior que no existe.
  const movimientos = (datos.movimientos ?? []).map((m) => ({
    ...m,
    fecha: fechaFiltro(m.creado_en),
    evento: m.tipo,
    fisico: m.delta_fisico,
    reservado: m.delta_reservado,
    pedido: m.pedido_id ?? "—",
    anterior: "—",
    actual: "—",
  }));
  const carritos = datos.carritoActual ? [datos.carritoActual.carrito].filter(Boolean) : datos.carritos ?? [];
  if (carritos.length > 1)
    throw new Error(
      "Hay más de un carrito activo para este usuario. Revisa la integridad de la base de datos.",
    );

  const carrito = carritos[0] ?? null;
  const items = (datos.carritoActual?.items ?? datos.items ?? [])
    .filter((i) => i.carrito_id === carrito?.id)
    .map((i) => {
      const p = i.producto
        ? producto(i.producto)
        : porProducto.get(i.producto_id);
      if (!p || !Number.isFinite(p.precio))
        throw new Error(`No se pudo recuperar el producto del item #${i.id}.`);
      return { ...i, nombre: p.nombre, precio: p.precio, imagen: p.imagen };
    });

  const reembolsos = (datos.reembolsos ?? []).map((r) => {
    const pago = porPago.get(r.pago_id);
    const pedido = porPedido.get(r.pedido_id ?? pago?.pedido_id);
    return {
      ...r,
      fecha: fechaFiltro(r.creado_en),
      fechaCompleta: formatearFecha(r.creado_en),
      estado: r.estado_solicitud,
      total: Number(r.importe),
      pedido_id: pedido?.id,
      registro_usuario: pedido?.registro_usuario,
      detalles: pedido?.detalles.filter(d=>d.id===r.detalle_pedido_id) ?? [],
      estadoPedido: pedido?.estado,
      metodo: pedido?.metodo,
      pago: pedido?.pago,
      aprobado: r.revisado_por_id,
      reembolsado: formatearFecha(r.reembolsado_en ?? r.creado_en_mp),
    };
  });
  
  const informes = (datos.informes ?? []).map((i) => ({
    ...i,
    fecha: fechaFiltro(i.fecha_creacion),
    desde: i.fecha_inicio,
    hasta: i.fecha_final,
    url: i.archivo,
  }));
  return {
    categoriasSinGarantia: datos.categoriasSinGarantia ?? [],
    productos,
    pedidos,
    detalles,
    historialPedidos: datos.historialPedidos ?? [],
    carrito,
    carritoRevision: datos.carritoActual?.revision ?? "",
    carritoPagoEnLinea: datos.carritoActual?.pago_en_linea ?? null,
    items,
    movimientos,
    sesiones,
    usuarios,
    pagos,
    eventosPago,
    notificaciones: datos.notificaciones ?? [],
    reembolsos,
    informes,
  };
}
