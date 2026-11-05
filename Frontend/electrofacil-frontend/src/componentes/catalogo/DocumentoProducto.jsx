import { urlArchivo } from "../../services/clienteHttp.js";

// Un PDF opcional por producto. No seleccionar otro conserva el documento actual.
export default function DocumentoProducto({ actual, disabled }) {
  return (
    <section aria-label="Documento técnico">
      <label className="campo">
        <span>
          {actual
            ? <strong>Cambiar documento técnico (PDF)</strong>
            : <strong>Añadir documento técnico (PDF)</strong>}
        </span>
        <input
          aria-label="Archivo PDF"
          type="file"
          name="documento"
          accept="application/pdf,.pdf"
          disabled={disabled}
        />
      </label>
      <small>
        Un PDF por producto, hasta 10 MB y sin contraseña. Elegir otro sustituye
        el actual al guardar.
      </small>
      {actual && (
        <p>
          <a
            href={urlArchivo(actual)}
            target="_blank"
            rel="noopener noreferrer"
          >
            Ver documento actual
          </a>
        </p>
      )}
    </section>
  );
}
