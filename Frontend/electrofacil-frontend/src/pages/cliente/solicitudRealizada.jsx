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
          Acude a la tienda. Si recibiste los productos, lleva los artículos por los cuales solicitas el reembolso.
        </li>
        <li>Si recibiste los artículos, lleva también la caja y el empaque original.</li>
        <li>
          El personal revisará tu solicitud y, cuando corresponda, el estado de los artículos para aprobarla o denegarla.
        </li>
        <li>
          Si se aprueba, recibirás un código de seis dígitos para cobrar en efectivo en mostrador, incluso si pagaste en línea.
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
