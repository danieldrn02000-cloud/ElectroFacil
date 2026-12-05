import { useEffect, useState } from "react";
import Boton from "../Boton.jsx";
import { obtenerCodigoDevolucion, solicitarDevolucion } from "../../services/pedidos.js";

const moneda = new Intl.NumberFormat("es-MX", { style: "currency", currency: "MXN" });

function DevolucionCliente({ pedido }) {
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    //si no hay devolucion solicitada, no se hace la petición para obtener el código de devolución
    if (!pedido.devolucion_solicitada) return;

    const control = new AbortController(); //control para abortar la petición si el componente se desmonta antes de que termine
    //se obtiene el código de devolución del backend, se actualiza el estado con los datos obtenidos
    obtenerCodigoDevolucion(pedido.id, control.signal)
      .then(setDatos)
      .catch((fallo) => {
        if (fallo.name !== "AbortError") setError(fallo.message);
      });
    return () => control.abort();
  }, [pedido.id, pedido.devolucion_solicitada]);

  //solicitud al backend para generar el código de devolución, se actualiza el estado con los datos obtenidos
  async function solicitar() {
    setError("");
    setDatos(await solicitarDevolucion(pedido.id));
  }

  return (
    <section className="pedido-devolucion">
      {datos ? (
        <div aria-live="polite">
          <b>Código de devolución</b>{" "}
          <output className="codigo-recoleccion">{datos.codigo.slice(0, 3)} {datos.codigo.slice(3)}</output>
          <p>Presenta este código en  mostrador para recibir {moneda.format(datos.importe)} en efectivo.</p>
        </div>
      ) : (
        <Boton type="button" className="reembolso-amarillo" onClick={solicitar}>
          {pedido.devolucion_solicitada ? "Ver código de devolución" : "Solicitar devolución"}
        </Boton>
      )}
      {error && !datos && <p role="alert" className="error-formulario">{error}</p>}
    </section>
  );
}

function DevolucionPersonal({ pedido, accion }) {
  const [codigo, setCodigo] = useState("");
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);

  if (!pedido.devolucion_solicitada) {
    return <p>El cliente puede generar el código de devolución desde su pedido.</p>;
  }

  async function validar(evento) {
    evento.preventDefault();
    if (enviando || codigo.length !== 6) return;
    setEnviando(true);
    setError("");
    try {
      await accion("finalizar-devolucion", { pedido, codigo });
      setCodigo("");
    } catch (fallo) {
      setError(fallo.message);
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form className="pedido-devolucion" onSubmit={validar} aria-busy={enviando}>
      <div className="pedido-validar-devolucion">
        <label htmlFor="codigo-devolucion">Ingresa el código de devolución</label>
        
        <input id="codigo-devolucion" type="text" inputMode="numeric" autoComplete="off"
          placeholder="XXX XXX" value={codigo} disabled={enviando} required
          onChange={(evento) => setCodigo(evento.target.value.replace(/[^0-9]/g, "").slice(0, 6))} />
        
        <Boton type="submit" disabled={enviando || codigo.length !== 6} cargando={enviando}>Validar</Boton>
      </div>
      <p>Verifica el código para registrar la entrega de {moneda.format(pedido.importe_devolucion)} en efectivo.</p>
      {error && <p role="alert" className="error-formulario">{error}</p>}
    </form>
  );
}

export default function DevolucionPedido({ pedido, personal, accion }) {
  return personal
    ? <DevolucionPersonal pedido={pedido} accion={accion} />
    : <DevolucionCliente pedido={pedido} />;
}
