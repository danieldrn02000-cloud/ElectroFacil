import { useId, useState } from "react";

export default function CampoContrasena({ titulo, disabled, ...props }) {
  const [visible, setVisible] = useState(false);
  const id = useId();
  const accion = visible ? "Ocultar" : "Mostrar";
  return (
    <div className="campo">
      <label htmlFor={id}>{titulo}</label>
      <div className="campo-contrasena">
        <input {...props} id={id} type={visible ? "text" : "password"} disabled={disabled} />
        <button
          type="button"
          className="contrasena-visibilidad"
          aria-controls={id}
          aria-label={`${accion} ${titulo.toLowerCase()}`}
          disabled={disabled}
          onClick={() => setVisible(!visible)}
        >
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor"
            strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M2 12s3.6-6 10-6 10 6 10 6-3.6 6-10 6-10-6-10-6Z" />
            <circle cx="12" cy="12" r="2.5" />
            {visible && <path d="m4 4 16 16" />}
          </svg>
        </button>
      </div>
    </div>
  );
}
