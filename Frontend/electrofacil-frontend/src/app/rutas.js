// Nombres de páginas y rutas públicas, independientes del estado de autenticación.
const PAGINAS = [
  "solicitarReembolso", "solicitudRealizada", "CategoriasSinGarantia",
  "ProcesandoPago", "falloPago", "CambioMetodoPagoCheckout",
  "NuevoAbastecimiento",
  "detalle_movimiento", "Reprogramacion", "CambioMetodoPago",
  "CodigoRegistro", "CambiarContrasena", "ReestablecerContrasena", "DetalleNotificacion",
  "MotivoSuspensionBaja",
  "AnadirSugerencia", "AgradecimientoSugerencia", "Sugerencias",
  "Bienvenida", "Acceso", "IniciarSesion", "Registro", "Principal", "Productos",
  "Categoria", "Producto", "Carrito", "MisPedidos", "DetallePedido", "PedidoRealizado",
  "MisReembolsos", "DetalleReembolso", "MiSesion", "Panel", "Pedidos", "Reembolsos",
  "Inventario", "AnadirCategoria", "AnadirProducto", "FinalizarPedido", "Historial",
  "Informes", "Usuarios", "MisPagos", "EventosPago", "Notificaciones", "AnadirUsuario", "DetalleUsuario",
];
//recorre cada arreglo de paginas y transforma cada nombre en un par como: "principal":"Principal", "misesion":"MiSesion"
const POR_NOMBRE = new Map(PAGINAS.map((pagina) => [pagina.toLowerCase(), pagina]));
//clasificacion de paginas:
const PUBLICAS = new Set(["CodigoRegistro", "ReestablecerContrasena", "Bienvenida", "Acceso", "IniciarSesion", "Registro"]);
const CON_ID = new Set([
  "solicitarReembolso", "solicitudRealizada",
  "ProcesandoPago", "falloPago", "CambioMetodoPagoCheckout",
  "detalle_movimiento", "Reprogramacion", "CambioMetodoPago",
  "Categoria", "Producto", "DetallePedido", "PedidoRealizado", "DetalleReembolso",
  "AnadirCategoria", "AnadirProducto", "FinalizarPedido", "DetalleUsuario", "DetalleNotificacion",
  "MotivoSuspensionBaja",
]); //permiten un identificador
const CON_SELECCION = new Set([
  "solicitarReembolso", "solicitudRealizada",
  "detalle_movimiento", "Reprogramacion", "CambioMetodoPago",
  "Categoria", "Producto", "DetallePedido", "PedidoRealizado", "DetalleReembolso", "FinalizarPedido", "DetalleUsuario", "DetalleNotificacion",
  "MotivoSuspensionBaja",
]); //necesitan un objeto seleccionado para funcionar

export const esPaginaPublica = (pagina) => PUBLICAS.has(pagina);
export const requiereSeleccion = (pagina) => CON_SELECCION.has(pagina);

// Interpretar la URL: admite mayúsculas/minúsculas y evita rutas desconocidas.
export function leerRuta(inicial = "Bienvenida") {
  try {
    const partes = window.location.pathname //obtiene el caminio, sin dominio ni consulta
      .split("/") //lo divide, por ejemplo "" "Producto" "1"
      .filter(Boolean) //elimina elementos vacios
      .map(decodeURIComponent);   //interpreta caracteres decodificados en la URL
    
    //obtiene el nombre de la pagina
    const pagina = partes.length === 0 ? inicial : POR_NOMBRE.get(partes[0].toLowerCase());
    if (
      !pagina ||
      partes.length > 2 ||
      (partes.length === 2 && !CON_ID.has(pagina))
    ) {
      return {
        pagina: "NoEncontrada",
        seleccion: null,
        idSeleccion: null,
        busqueda: "",
      };
    }
    //obtiene id de seleccion, si no hay no lo pone
    const idSeleccion = partes[1] ?? null;
    const parametros = new URLSearchParams(window.location.search);

    // Los datos se recuperan de sus fuentes actuales; no revivir objetos antiguos del historial.
    return {
      pagina,
      idSeleccion,
      categoriaInicialId: pagina === "AnadirProducto" && idSeleccion === null ? parametros.get("categoria") : null,
      accionUsuario: parametros.get("accion") === "baja" ? "baja" : "suspender",
      flujo: ["alta", "recuperacion"].includes(parametros.get("flujo"))
        ? parametros.get("flujo") : "registro",
      busqueda: parametros.get("buscar") ?? "",
    };
  } catch {
    return {
      pagina: "NoEncontrada",
      seleccion: null,
      idSeleccion: null,
      busqueda: "",
    };
  }
}

// Construir direcciones con identificadores para poder recargar pantallas de detalle.
export function crearDireccion(destino, dato = null, busqueda = "") {
  //obtiene la pagina, si no manda a la pagina de no encontrada
  const pagina = POR_NOMBRE.get(destino.toLowerCase()) ?? "NoEncontrada";
  //obtiene id
  const id = CON_ID.has(pagina) && dato?.id != null? `/${encodeURIComponent(dato.id)}` : "";
  const parametros = new URLSearchParams();
  if (busqueda) parametros.set("buscar", busqueda);
  if (pagina === "AnadirProducto" && !id && dato?.categoria_id != null) parametros.set("categoria", dato.categoria_id);
  if (pagina === "CodigoRegistro" && ["alta", "recuperacion"].includes(dato?.flujo)) parametros.set("flujo", dato.flujo);
  if (pagina === "MotivoSuspensionBaja" && ["suspender", "baja"].includes(dato?.accion)) parametros.set("accion", dato.accion);
  const consulta = parametros.size ? `?${parametros}` : "";
  return { pagina, url: `/${pagina}${id}${consulta}` };
}

// En enlaces directos, recuperar la selección desde los módulos disponibles.
export function resolverSeleccion({ pagina, idSeleccion }, datos = {}) {
  if (idSeleccion === null) return null;
  const colecciones = {
    detalle_movimiento: datos.movimientos,
    Categoria: datos.categorias,
    AnadirCategoria: datos.categorias,
    Producto: datos.productos,
    AnadirProducto: datos.productos,
    DetallePedido: datos.pedidos,
    solicitarReembolso: datos.pedidos,
    solicitudRealizada: datos.reembolsos,
    PedidoRealizado: datos.pedidos,
    FinalizarPedido: datos.pedidos,
    Reprogramacion: datos.pedidos,
    CambioMetodoPago: datos.pedidos,
    DetalleReembolso: datos.reembolsos,
    DetalleUsuario: datos.usuarios,
    MotivoSuspensionBaja: datos.usuarios,
    DetalleNotificacion: datos.notificaciones,
  };
  return (
    colecciones[pagina]?.find((dato) => String(dato.id ?? dato.registro) === idSeleccion) ?? null
  );
}
