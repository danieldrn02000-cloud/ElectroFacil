import { formatearFecha } from "../utils/formatearFecha.js";

const nombresEventos = { devolucion_solicitada: "Código de devolución generado", devolucion_completada: "Devolución entregada en efectivo", creado: "Pedido creado", listo: "Pedido listo", entregado: "Pedido entregado", entregado_mostrador: "Venta entregada en mostrador", prorroga_por_vencimiento: "Inicio automático de prórroga", cancelado_por_vencimiento: "Pedido cancelado por vencimiento", cancelado_por_cliente: "Pedido cancelado por el cliente", reprogramado_por_cliente: "Pedido reprogramado por el cliente" };
const nombreEvento = (tipo) => tipo.startsWith("detalle_listo:") ? "Producto marcado como listo" : tipo === 'metodo_pago_en_linea' ? 'Pago en línea confirmado' : nombresEventos[tipo] ?? tipo;

// Eventos reales asociados al pedido seleccionado, con autor y fecha de registro.
export default function HistorialPedido({ eventos = [] }) {
  return (
    <section>
      <h2>Historial del pedido</h2>

      <div className="lista" tabIndex={0} aria-label="Historial del pedido">
        {eventos.map((e) => (
          <article className="tarjeta-registro" key={e.id}>
            <strong>{nombreEvento(e.tipo_evento)}</strong>
            <p>{formatearFecha(e.creado_en)}</p>
            <p>Responsable: {e.usuario_id ?? "Sistema"}</p>
          </article>
        ))}
        
        {!eventos.length && <p>No hay eventos registrados.</p>}
      </div>
    </section>
  );
}
