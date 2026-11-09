import { useEffect, useRef } from "react";
import Boton from "../Boton.jsx";

// Modal nativo: ocupa la pantalla, contiene el foco y admite cierre con Escape.
export default function QrPantallaCompleta({ qr, pedidoId, cerrar }) {
  const dialogo = useRef(null);
  useEffect(() => {
    const elemento = dialogo.current;
    const desbordamiento = document.documentElement.style.overflow;
    document.documentElement.style.overflow = "hidden";
    elemento.showModal();
    return () => {
      elemento.close();
      document.documentElement.style.overflow = desbordamiento;
    };
  }, []);
  return (
    <dialog
      ref={dialogo}
      className="qr-pantalla-completa"
      aria-label={`Código QR del pedido ${pedidoId}`}
      onCancel={(e) => {
        e.preventDefault();
        cerrar();
      }}
    >
      <Boton
        className="qr-cerrar"
        aria-label="Cerrar código QR"
        onClick={cerrar}
      >
        X
      </Boton>
      <img src={qr} alt={`Código QR para recoger el pedido ${pedidoId}`} />
    </dialog>
  );
}
