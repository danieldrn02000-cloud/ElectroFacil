import { useState } from "react";
import Boton from "./Boton.jsx";
import DialogoInformacion from "./DialogoInformacion.jsx";

export default function EncabezadoConAyuda({ titulo, tema, children }) {
  const [abierta, setAbierta] = useState(false);

  return (
    <>
      <header className="encabezado-con-ayuda">
        <h1>{titulo}</h1>
        <Boton type="button" className="boton-informacion" aria-haspopup="dialog"
          aria-label={tema} title={tema} onClick={() => setAbierta(true)}>
          <svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true" focusable="false">
            <circle cx="12" cy="12" r="10" fill="currentColor" />
            <circle cx="12" cy="7" r="1.3" fill="white" />
            <path d="M12 10v7" stroke="white" strokeWidth="2.4" strokeLinecap="round" />
          </svg>
        </Boton>
      </header>
      {abierta && (
        <DialogoInformacion titulo={tema} cerrar={() => setAbierta(false)}>
          {children}
        </DialogoInformacion>
      )}
    </>
  );
}
