import Boton from "../../componentes/Boton.jsx";
import { etiquetaReembolso } from "../../utils/estadosReembolso.js";

// Instrucciones de revisión presencial; la solicitud conserva su estado al recargar o cancelar.
export default function SolicitudRealizada({ seleccion: r, navegar, accion }) {
  return (
    <section className="solicitud-realizada">
      <h1>Tu solicitud de reembolso ha sido enviada</h1>
      <p className={`reembolso-estado reembolso-${r.estado}`}>
        Estado de la solicitud: {etiquetaReembolso(r.estado)}
      </p>
      
      <h2>DETALLES DE REEMBOLSOS:</h2>
      <ul>
        <li>
          Acude a la tienda y lleva los productos por los cuales solicitas el
          reembolso.
        </li>
        <li>Debes traer la caja y el empaque original.</li>
        <li>
          El personal revisará los artículos y aprobará o denegará la solicitud
          según su estado.
        </li>
        <li>
          Si se aprueba, la devolución corresponderá al método de pago:{" "}
          {r.metodo_devolucion === "en_linea" ? "en línea" : "en efectivo"}.
        </li>
      </ul>
      <p>
        Crear la solicitud no implica que el reembolso haya sido aprobado ni que
        se haya devuelto dinero.
      </p>
      <div className="acciones-checkout">
        <Boton
          className="reembolso-amarillo"
          onClick={() => navegar("DetalleReembolso", r)}
        >
          Detalles del reembolso
        </Boton>
        <Boton
          className="reembolso-cancelar"
          disabled={r.estado !== "pendiente"}
          onClick={() => accion("cancelar-reembolso-cliente", r)}
        >
          Cancelar solicitud de reembolso
        </Boton>
        <Boton onClick={() => navegar("Principal")}>
          Volver a la página principal
        </Boton>
      </div>
    </section>
  );
}
