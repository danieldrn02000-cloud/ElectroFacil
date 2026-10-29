
import { Campo } from "../../componentes/componentes.jsx";
import { useFormularioCatalogo } from "../../hooks/useFormularioCatalogo.js";
export default function AnadirCategoria({ seleccion, accion, navegar }) {
const { enviar, error, enviando } = useFormularioCatalogo("categoria", seleccion, accion);
return (
    <form
        className="formulario categoria-form"
        onSubmit={enviar}
        aria-busy={enviando}
    >
        <h1>{seleccion ? "Editar" : "Añadir"} categoría</h1>
        <Campo
            name="nombre"
            placeholder="nombre"
            defaultValue={seleccion?.nombre}
            required
            maxLength={100}
            disabled={enviando}
        />
        {seleccion && <label className="catalogo-check"><input type="checkbox" name="activa" defaultChecked={seleccion.activa} disabled={enviando} />Categoría activa</label>}
        {error && <p className="error-formulario" role="alert">{error}</p>}
        <button type="button" disabled={enviando} onClick={() => navegar("Inventario")}>
            cancelar
        </button>
        <button type="submit" disabled={enviando}>{enviando ? "Guardando..." : seleccion ? "Guardar cambios" : "Añadir categoría"}</button>
    </form>
);
}
