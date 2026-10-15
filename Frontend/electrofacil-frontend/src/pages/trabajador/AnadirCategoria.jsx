
import { Campo } from "../../componentes/componentes.jsx";
export default function AnadirCategoria({ seleccion, accion, navegar }) {
return (
    <form
        className="formulario categoria-form"
        onSubmit={(e) => {
            e.preventDefault();
            accion("guardar-categoria", {
            id: seleccion?.id,
            nombre: new FormData(e.currentTarget).get("nombre"),
            });
        }}
    >
        <h1>{seleccion ? "Editar" : "Añadir"} categoría</h1>
        <Campo
            name="nombre"
            placeholder="nombre"
            defaultValue={seleccion?.nombre}
            required
        />
        <button type="button" onClick={() => navegar("Inventario")}>
            cancelar
        </button>
        <button>{seleccion ? "Guardar cambios" : "Añadir categoría"}</button>
    </form>
);
}
