import Boton from "../../componentes/Boton.jsx";

import IconoCategoria from "../../componentes/catalogo/IconoCategoria.jsx";
import { Campo } from "../../componentes/componentes.jsx";
import { useFormularioCatalogo } from "../../hooks/useFormularioCatalogo.js";
export default function AnadirCategoria({ seleccion, accion, navegar }) {
  const { enviar, error, enviando } = useFormularioCatalogo(
    "categoria",
    seleccion,
    accion,
  );
  return (
    <form
      className="formulario categoria-form"
      onSubmit={enviar}
      aria-busy={enviando}
    >
      <h1>{seleccion ? "Editar" : "Añadir"} categoría</h1>
      <Campo
        titulo="Nombre"
        name="nombre"
        placeholder="nombre"
        defaultValue={seleccion?.nombre}
        required
        maxLength={100}
        disabled={enviando}
      />
      <label className="campo categoria-icono">
        <span>Seleccionar icono SVG</span>
        <input
          name="icono"
          type="file"
          accept="image/svg+xml,.svg"
          disabled={enviando}
        />
        <small>
          Un SVG de hasta 128 KB. Seleccionar otro sustituye el actual.
        </small>
        <a
          href="https://tabler.io/icons"
          target="_blank"
          rel="noopener noreferrer"
        >
          Buscar iconos en tabler Icons
        </a>
        <IconoCategoria referencia={seleccion?.icono_url} />
      </label>
      
      {error && (
        <p className="error-formulario" role="alert">
          {error}
        </p>
      )}
      <Boton type="submit" cargando={enviando} disabled={enviando}>
        {enviando
          ? "Guardando..."
          : seleccion
            ? "Guardar cambios"
            : "Añadir categoría"}
      </Boton>
      <Boton
        type="button"
        disabled={enviando}
        onClick={() => navegar("Inventario")}
      >
        cancelar
      </Boton>
    </form>
  );
}
