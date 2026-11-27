import Boton from "../Boton.jsx";
import { etiquetaReembolso } from "../../utils/estadosReembolso.js";

// Las fichas de ambas interfaces conservan el producto histórico y los colores de decisión.
export default function ListaReembolsos({
  reembolsos = [],
  navegar,
  personal = false,
}) {
  return (
    <>
      {reembolsos.map((r) => (
        <article className="reembolso-resumen" key={r.id}>
          <div className="reembolso-fecha-estado">
            <strong className="reembolso-fecha">{r.fechaCompleta}</strong>
            <strong className={`reembolso-estado reembolso-${r.estado}`}>
              {etiquetaReembolso(r.estado)}
            </strong>
          </div>
          <div className="reembolso-tarjeta">
            <div>
              <p><b>ID: </b>#{r.id}</p>
              <p>
                <b>Producto:</b>{" "}
                {r.detalles[0]?.nombre ??
                  "Solicitud anterior sin producto registrado"}
              </p>
              {personal && <p><b>Usuario: </b>{r.registro_usuario ?? "—"}</p>}
              <p><b>Total: </b>${r.total.toFixed(2)}</p>
            </div>
            <Boton
              className="reembolso-amarillo"
              onClick={() => navegar("DetalleReembolso", r)}
            >
              Detalles del reembolso
            </Boton>
          </div>
        </article>
      ))}

      {!reembolsos.length && <p>No hay solicitudes de reembolso.</p>}
    </>
  );
}
