import Boton from '../../componentes/Boton.jsx';
import { formatearFecha } from '../../utils/formatearFecha.js';
import { nombreEvento, colorEvento } from '../../utils/eventosInventario.js';

// Solo fotografías guardadas; nunca usar stock actual como si fuera histórico.
export default function DetalleMovimiento({ seleccion: m, navegar }) {
  return <section className="detalle-movimiento"><h1>Detalles del movimiento</h1>
    <div className="movimiento-columnas"><div>
      <p><b>ID:</b> #{m.id}</p><p><b>Fecha:</b> {formatearFecha(m.creado_en)}</p>
      <p><b>Tipo de evento:</b> <span className={colorEvento(m.evento)}>{nombreEvento(m.evento)}</span></p>
      <h2>Stock físico</h2><p>Anterior: {m.fisico_anterior ?? 'No registrado'}</p><p>Actual: {m.fisico_actual ?? 'No registrado'}</p><p>Delta físico: {m.fisico}</p>
      <h2>Stock reservado</h2><p>Anterior: {m.reservado_anterior ?? 'No registrado'}</p><p>Actual: {m.reservado_actual ?? 'No registrado'}</p><p>Delta reservado: {m.reservado}</p>
    </div><div><p><b>Nombre del producto:</b> {m.producto_nombre ?? `Producto #${m.producto_id}`}</p>
      <p><b>Usuario responsable:</b> {m.responsable_registro ?? 'Sistema'}</p><p><b>Rol del usuario:</b> {m.responsable_rol ?? 'No registrado'}</p><p><b>Pedido:</b> {m.pedido}</p>
    </div></div><Boton onClick={() => navegar('Historial')}>Volver al historial</Boton></section>;
}
