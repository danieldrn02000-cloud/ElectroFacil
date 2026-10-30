import { Campo } from "../../componentes/componentes.jsx";
import { useFormularioCatalogo } from "../../hooks/useFormularioCatalogo.js";
import ImagenProducto from "../../componentes/catalogo/ImagenProducto.jsx";

export default function AnadirProducto({
  categorias,
  seleccion,
  accion,
  navegar,
}) {
  const p = seleccion || {};
  const { enviar, error, enviando } = useFormularioCatalogo(
    "producto",
    seleccion,
    accion,
  );

  // Campos del DTO real; estado y errores se coordinan fuera de la página.
  return (
    <form className="catalogo-form" onSubmit={enviar} aria-busy={enviando}>
      <div className="encabezado">
        <h1>{p.id ? "Editar" : "Añadir"} producto</h1>
        <button
          type="button"
          disabled={enviando}
          onClick={() => navegar("Inventario")}
        >
          Cancelar
        </button>
  
      </div>
      <div className="dos-columnas">
        <div className="formulario">
          <Campo
            titulo="Nombre"
            name="nombre"
            defaultValue={p.nombre}
            maxLength={100}
            required
            disabled={enviando}
          />
          <label className="campo">
            <span>Categoría</span>
            <select
              aria-label="Selecciona categoría"
              name="categoria_id"
              defaultValue={p.categoria_id || ""}
              required
              disabled={enviando}
            >
              <option value="" disabled>
                Selecciona categoría ↓
              </option>
              {categorias.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.nombre}
                  {c.activa ? "" : " (inactiva)"}
                </option>
              ))}
            </select>
          </label>
          <Campo
            titulo="Existencias físicas totales"
            name="stock_fisico"
            type="number"
            min="0"
            max="2147483647"
            step="1"
            defaultValue={p.stock_fisico ?? 0}
            required
            disabled={enviando}
          />
          <Campo
            titulo="Indica porcentaje mínimo de venta en línea"
            name="porcentaje_escasez"
            type="number"
            min="0"
            max="100"
            step="0.01"
            defaultValue={p.porcentaje_escasez ?? 15}
            required
            disabled={enviando}
          />
          {p.id && (
            <p>
              Unidades reservadas: {p.stock_reservado}. 
            </p>
          )}
        </div>
        <div className="formulario">
          <Campo
            titulo="Precio"
            name="precio"
            type="number"
            min="0.01"
            max="99999999.99"
            step="0.01"
            defaultValue={p.precio}
            required
            disabled={enviando}
          />
          <Campo
            titulo="Documento técnico (URL, opcional)"
            name="doc_tecnico_url"
            inputMode="url"
            defaultValue={p.doc_tecnico_url ?? ""}
            disabled={enviando}
          />
          {/* Una imagen opcional; seleccionar otra sustituye la actual al guardar. */}
          <ImagenProducto
            actual={p.imagen_url ?? p.imagen}
            disabled={enviando}
          />
          <label>
            Descripción del producto
            <textarea
              name="descripcion"
              defaultValue={p.descripcion ?? ""}
              disabled={enviando}
            />
          </label>
          {p.id && (
            <label className="catalogo-check">
              <input
                type="checkbox"
                name="activo"
                defaultChecked={p.activo}
                disabled={enviando}
              />
              Producto activo
            </label>
          )}
        </div>
      </div>
      {error && (
        <p className="error-formulario" role="alert">
          {error}
        </p>
      )}
      <button type="submit" disabled={enviando}>
        {enviando
          ? "Guardando..."
          : p.id
            ? "Guardar cambios"
            : "Añadir producto"}
      </button>
    </form>
  );
}
