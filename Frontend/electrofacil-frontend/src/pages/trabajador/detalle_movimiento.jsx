import Boton from "../../componentes/Boton.jsx";
import { formatearFecha } from "../../utils/formatearFecha.js";
import { nombreEvento, colorEvento } from "../../utils/eventosInventario.js";

// Solo fotografías guardadas; nunca usar stock actual como si fuera histórico.
export default function DetalleMovimiento({ seleccion: m, navegar }) {

  return (
    <section className="detalle-movimiento">
      <h1>Detalles del movimiento</h1>
      <div className="movimiento-columnas">
        <div>
          <p>
            <b>ID:</b> #{m.id}
          </p>
          <p>
            <b>Fecha:</b> {formatearFecha(m.creado_en)}
          </p>
          <p>
            <b>Tipo de evento:</b>{" "}
            <span className={colorEvento(m.evento)}>
              {nombreEvento(m.evento)}
            </span>
          </p>
          <p>
            <b>Nombre del producto:</b>{" "}
            {m.producto_nombre ?? `Producto #${m.producto_id}`}
          </p>
          <p>-----------------------------------------------------------------</p>
          <p>
            <b>Usuario responsable:</b> {m.responsable_registro ?? "Sistema"}
          </p>
          <p>
            <b>Rol del usuario:</b> {m.responsable_rol ?? "No registrado"}
          </p>
          <p>
            <b>Pedido:</b> {m.pedido}
          </p>
          
        </div>

        <div>
          <h2><strong>Stock físico</strong></h2>
          <p><b>Anterior: </b> {m.fisico_anterior ?? "No registrado"}</p>
          <p><b>Actual: </b>{m.fisico_actual ?? "No registrado"}</p>
          <p><b>Delta fisico </b>{m.fisico}</p>

          <h2><strong>Stock reservado</strong></h2>
          <p><b>Anterior: </b>{m.reservado_anterior ?? "No registrado"}</p>
          <p><b>Actual: </b> {m.reservado_actual ?? "No registrado"}</p>
          <p><b>Delta Reservado: </b> {m.reservado}</p>
        </div>
      </div>
      <Boton onClick={() => navegar("Historial")}>Volver al historial</Boton>
    </section>
  );
}
