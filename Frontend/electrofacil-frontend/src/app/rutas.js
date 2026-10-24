// Nombres de páginas y rutas públicas, independientes del estado de autenticación.
const PAGINAS = [
  "Bienvenida", "Acceso", "IniciarSesion", "Registro", "Principal", "Productos",
  "Categoria", "Producto", "Carrito", "MisPedidos", "DetallePedido", "PedidoRealizado",
  "MisReembolsos", "DetalleReembolso", "MiSesion", "Panel", "Pedidos", "Reembolsos",
  "Inventario", "AnadirCategoria", "AnadirProducto", "FinalizarPedido", "Historial",
  "Informes", "Usuarios",
];
const POR_NOMBRE = new Map(PAGINAS.map((pagina) => [pagina.toLowerCase(), pagina]));
const PUBLICAS = new Set(["Bienvenida", "Acceso", "IniciarSesion", "Registro"]);
const CON_ID = new Set([
  "Categoria", "Producto", "DetallePedido", "PedidoRealizado", "DetalleReembolso",
  "AnadirCategoria", "AnadirProducto", "FinalizarPedido",
]);
const CON_SELECCION = new Set([
  "Categoria", "Producto", "DetallePedido", "PedidoRealizado", "DetalleReembolso", "FinalizarPedido",
]);

export const esPaginaPublica = (pagina) => PUBLICAS.has(pagina);
export const requiereSeleccion = (pagina) => CON_SELECCION.has(pagina);

// Interpretar la URL: admite mayúsculas/minúsculas y evita rutas desconocidas.
export function leerRuta(inicial = "Bienvenida") {
  try {
    const partes = window.location.pathname.split("/").filter(Boolean).map(decodeURIComponent);
    const pagina = partes.length === 0 ? inicial : POR_NOMBRE.get(partes[0].toLowerCase());
    if (!pagina || partes.length > 2 || (partes.length === 2 && !CON_ID.has(pagina))) {
      return { pagina: "NoEncontrada", seleccion: null, idSeleccion: null, busqueda: "" };
    }
    const idSeleccion = partes[1] ?? null;
    const guardado = window.history.state?.electrofacil;
    const coincide = guardado?.pagina === pagina && String(guardado.seleccion?.id ?? "") === (idSeleccion ?? "");
    return {
      pagina,
      idSeleccion,
      seleccion: coincide ? guardado.seleccion : null,
      busqueda: new URLSearchParams(window.location.search).get("buscar") ?? "",
    };
  } catch {
    return { pagina: "NoEncontrada", seleccion: null, idSeleccion: null, busqueda: "" };
  }
}

// Construir direcciones con identificadores para poder recargar pantallas de detalle.
export function crearDireccion(destino, dato = null, busqueda = "") {
  const pagina = POR_NOMBRE.get(destino.toLowerCase()) ?? "NoEncontrada";
  const id = CON_ID.has(pagina) && dato?.id != null ? `/${encodeURIComponent(dato.id)}` : "";
  const consulta = busqueda ? `?${new URLSearchParams({ buscar: busqueda })}` : "";
  return { pagina, url: `/${pagina}${id}${consulta}` };
}

// En enlaces directos, recuperar la selección desde los módulos disponibles.
export function resolverSeleccion({ pagina, seleccion, idSeleccion }, datos) {
  if (seleccion) return seleccion;
  if (idSeleccion === null) return null;
  const colecciones = {
    Categoria: datos.categorias, AnadirCategoria: datos.categorias,
    Producto: datos.productos, AnadirProducto: datos.productos,
    DetallePedido: datos.pedidos, PedidoRealizado: datos.pedidos, FinalizarPedido: datos.pedidos,
    DetalleReembolso: datos.reembolsos,
  };
  return colecciones[pagina]?.find((dato) => String(dato.id) === idSeleccion) ?? null;
}
