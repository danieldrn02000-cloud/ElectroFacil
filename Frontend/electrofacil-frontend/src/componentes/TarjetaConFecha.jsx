// Fecha fuera del recuadro oscuro, compartida por pagos, pedidos y reembolsos.
export default function TarjetaConFecha({ fecha, fechaIso, encabezadoAdicional, children }) {
  return <article className="registro-fechado">
    <header className="registro-encabezado">
      <h2 className="registro-fecha">Fecha: <time dateTime={fechaIso || undefined}>{fecha}</time></h2>
      {encabezadoAdicional}
    </header>
    <div className="tarjeta-registro registro-contenido">{children}</div>
  </article>;
}
