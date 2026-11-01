// Fecha fuera del recuadro oscuro, compartida por pagos, pedidos y reembolsos.
export default function TarjetaConFecha({ fecha, fechaIso, children }) {
  return <article className="registro-fechado">
    <h2 className="registro-fecha">Fecha: <time dateTime={fechaIso || undefined}>{fecha}</time></h2>
    <div className="tarjeta-registro registro-contenido">{children}</div>
  </article>;
}
