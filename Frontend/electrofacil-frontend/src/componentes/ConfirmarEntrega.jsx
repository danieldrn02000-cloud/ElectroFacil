import { useEffect, useRef, useState } from "react";
import Boton from "./Boton.jsx";


export default function ConfirmarEntrega({ total, confirmar, cerrar, children }) {
  const dialogo = useRef(null);
  const enviando = useRef(false);
  const [ocupado, setOcupado] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const elemento = dialogo.current;
    elemento.showModal();
    return () => elemento.close();
  }, []);

  async function entregar() {
    if (enviando.current) return;
    enviando.current = true;
    setOcupado(true);
    setError("");

    try {
      await confirmar();
      cerrar();
    } catch (fallo) {
      setError(fallo.message || "No se pudo registrar la entrega.");
    } finally {
      enviando.current = false;
      setOcupado(false);
    }
  }
  return (
    <dialog
      ref={dialogo}
      className="confirmar-entrega"
      aria-labelledby="titulo-entrega"
      onCancel={(e) => {
        e.preventDefault();
        if (!enviando.current) cerrar();
      }}
    >
      <h1 id="titulo-entrega">Confirmar entrega de pedido</h1>
      <p className="entrega-total">TOTAL: ${total.toFixed(2)}</p>
      {children}
      {error && (
        <p role="alert" className="error-formulario">
          {error}
        </p>
      )}
      <Boton
        type="button"
        className="entrega-confirmar"
        disabled={ocupado}
        cargando={ocupado}
        onClick={entregar}
      >
        MARCAR PEDIDO COMO “ENTREGADO”
      </Boton>
      <Boton
        type="button"
        className="entrega-cancelar"
        disabled={ocupado}
        onClick={cerrar}
      >
        Cancelar
      </Boton>
    </dialog>
  );
}
