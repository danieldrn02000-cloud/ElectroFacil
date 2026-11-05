// Geometría de espera compartida; no contiene datos de ejemplo ni controles interactivos.
const TARJETAS = new Set(["Productos", "Categoria"]);
const DETALLES = new Set([
  "Producto",
  "DetallePedido",
  "PedidoRealizado",
  "DetalleReembolso",
  "FinalizarPedido",
]);

function Barra({ clase = "" }) {
  return <div className={`skeleton-bloque ${clase}`} />;
}

export default function SkeletonPagina({
  pagina = "lista",
  compacto = false,
  soloFilas = false,
  mensaje = "Cargando datos...",
}) {
  const perfil = ["MiSesion", "DetalleUsuario"].includes(pagina);
  const detalle = DETALLES.has(pagina) || perfil;
  const formulario = ["AnadirProducto", "AnadirCategoria"].includes(pagina);
  return (
    <div
      className={`skeleton-pagina ${compacto ? "skeleton-compacto" : ""}`}
      role="status"
      aria-label={mensaje}
      aria-busy="true"
    >
      <div aria-hidden="true">
        {!compacto && !soloFilas && <Barra clase="skeleton-titulo" />}
        {compacto ? (
          Array.from({ length: 6 }, (_, i) => (
            <Barra key={i} clase="skeleton-menu" />
          ))
        ) : pagina === "Principal" ? (
          <div className="skeleton-categorias">
            {Array.from({ length: 9 }, (_, i) => (
              <div key={i} className="skeleton-categoria">
                <Barra clase="skeleton-icono" />
                <Barra />
              </div>
            ))}
          </div>
        ) : TARJETAS.has(pagina) ? (
          <div className="skeleton-tarjetas">
            {Array.from({ length: 8 }, (_, i) => (
              <div className="skeleton-tarjeta" key={i}>
                <Barra clase="skeleton-foto" />
                <Barra />
                <Barra clase="skeleton-corta" />
              </div>
            ))}
          </div>
        ) : detalle || formulario ? (
          <>
            <div
              className={`skeleton-columnas ${perfil ? "skeleton-perfil" : ""}`}
            >
              <div className="skeleton-panel">
                {detalle && !perfil ? (
                  <Barra clase="skeleton-imagen" />
                ) : (
                  Array.from({ length: 5 }, (_, i) => <Barra key={i} />)
                )}
              </div>
              <div className="skeleton-panel">
                {Array.from({ length: perfil ? 4 : 5 }, (_, i) => (
                  <Barra key={i} />
                ))}
              </div>
            </div>
            <Barra clase="skeleton-accion" />
          </>
        ) : (
          <div className="skeleton-filas">
            {Array.from({ length: 4 }, (_, i) => (
              <div key={i}>
                <Barra clase="skeleton-fecha" />
                <div className="skeleton-fila">
                  <Barra />
                  <Barra clase="skeleton-corta" />
                  <Barra />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
