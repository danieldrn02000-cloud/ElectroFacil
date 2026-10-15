
import { Campo } from "../../componentes/componentes.jsx";
export default function AnadirProducto({
    categorias,
    seleccion,
    accion,
    navegar,
}) {
const p = seleccion || {};
    return (
        <form
        onSubmit={(e) => {
            e.preventDefault();
            const datos = Object.fromEntries(new FormData(e.currentTarget));
            accion("guardar-producto", { ...datos, id: p.id });
        }}
        >
        <div className="encabezado">
            <h1>{p.id ? "Editar" : "Añadir"} producto</h1>
            <button type="button" onClick={() => navegar("Inventario")}>
                Cancelar
            </button>
        </div>
        <div className="dos-columnas">
            <div className="formulario">
            <Campo
                name="nombre"
                placeholder="nombre"
                defaultValue={p.nombre}
                required
            />
            <select
                aria-label="Selecciona categoría"
                name="categoria_id"
                defaultValue={p.categoria_id || ""}
                required
            >
                <option value="" disabled>
                    Selecciona categoría ↓
                </option>
                {categorias.map((c) => (
                    <option key={c.id} value={c.id}>
                        {c.nombre}
                    </option>
                ))}
            </select>

            <Campo
                titulo="Valor del producto (si es que tiene)"
                name="valor"
                placeholder="valor"
                defaultValue={p.valor}
            />
            <Campo
                titulo="Existencias totales del producto"
                name="stock"
                placeholder="stock físico"
                type="number"
                min="0"
                step="1"
                defaultValue={p.stock}
                required
            />
            <Campo
                titulo="Indica porcentaje mínimo de venta en línea"
                name="porcentaje"
                placeholder="porcentaje escasez"
                type="number"
                min="0"
                max="100"
                step="any"
                defaultValue={p.porcentaje}
                required
            />

            </div>
                <div className="formulario">
                    <Campo
                        name="precio"
                        placeholder="precio"
                        type="number"
                        min="0"
                        step="0.01"
                        defaultValue={p.precio}
                        required
                    />
                    <Campo
                        titulo="Añade imagen"
                        name="imagen"
                        type="file"
                        accept="image/*"
                    />
                    <label>
                        Descripción del producto
                        <textarea name="descripcion" defaultValue={p.descripcion} />
                    </label>
                    <button>{p.id ? "Guardar cambios" : "Añadir producto"}</button>
                </div>
        </div>
        </form>
    );
}
