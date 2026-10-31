import Boton from "./Boton.jsx";
import { useEffect, useRef, useState } from "react";

// Diálogo nativo: conserva el foco, admite Escape y no envía solicitudes.
export default function MotivoRechazo({ contexto, cerrar, continuar }) {
  const dialogo = useRef(null);
  const [motivo, setMotivo] = useState("");
  useEffect(() => {
    const elemento = dialogo.current;
    elemento.showModal();
    return () => elemento.close();
  }, []);

  return (
    <dialog
      ref={dialogo}
      className="motivo-rechazo"
      aria-labelledby="titulo-motivo"
      onCancel={cerrar}
    >
      <form
        onSubmit={(e) => {
          e.preventDefault();
          continuar({ ...contexto, motivo: motivo.trim() });
          cerrar();
        }}
      >
        <h2 id="titulo-motivo">Escribe el motivo del rechazo del reembolso</h2>
        <label className="campo">
          <span>Motivo del rechazo</span>
          <textarea
            autoFocus
            required
            maxLength={2000}
            value={motivo}
            onChange={(e) => setMotivo(e.target.value)}
          />
          
        </label>
        <div className="acciones">
          <Boton type="button" onClick={cerrar}>
            Cancelar
          </Boton>
          <Boton type="submit" disabled={!motivo.trim()}>
            Continuar
          </Boton>
        </div>
      </form>
    </dialog>
  );
}
