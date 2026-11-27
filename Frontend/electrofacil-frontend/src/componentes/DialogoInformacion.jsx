import { useEffect, useId, useRef } from "react";
import Boton from "./Boton.jsx";

export default function DialogoInformacion({ titulo, cerrar, children }) {
  const dialogo = useRef(null);
  const idTitulo = useId();

  useEffect(() => {
    const ventana = dialogo.current;
    const anterior = document.activeElement;
    ventana.showModal();

    return () => {
      ventana.close();
      if (anterior?.isConnected) anterior.focus?.();
    };
  }, []);

  return (
    <dialog ref={dialogo} className="dialogo-informacion" aria-labelledby={idTitulo}
      onCancel={(evento) => { evento.preventDefault(); cerrar(); }}>
      <header>
        <h2 id={idTitulo}>{titulo}</h2>
        <Boton type="button" className="dialogo-informacion-cerrar"
          aria-label="Cerrar información" onClick={cerrar}>×</Boton>
      </header>
      {children}
      <Boton type="button" className="dialogo-informacion-entendido" onClick={cerrar}>
        Entendido
      </Boton>
    </dialog>
  );
}
