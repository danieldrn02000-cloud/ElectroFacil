import Boton from "../../componentes/Boton.jsx";
import { Campo } from "../../componentes/componentes.jsx";
import { useFormularioCatalogo } from "../../hooks/useFormularioCatalogo.js";
import ImagenProducto from "../../componentes/catalogo/ImagenProducto.jsx";
import DocumentoProducto from "../../componentes/catalogo/DocumentoProducto.jsx";
import PrecioProducto from "../../componentes/catalogo/PrecioProducto.jsx";
import ExistenciasProducto from "../../componentes/catalogo/ExistenciasProducto.jsx";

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
    <form className="catalogo-form catalogo-producto" onSubmit={enviar} aria-busy={enviando}>
      <div className="encabezado">
        <h1>{p.id ? "Editar" : "Añadir"} producto</h1>

      </div>
      <div className="dos-columnas">
        <div className="formulario">
          <Campo
            titulo={<strong>Nombre del producto</strong>}
            name="nombre"
            defaultValue={p.nombre}
            maxLength={100}
            required
            disabled={enviando}
          />
          <label className="campo">
            <span><strong>Categoría</strong></span>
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
          <Campo titulo={<strong>Valor del producto (opcional)</strong>} name="valor" defaultValue={p.valor === "—" ? "" : p.valor}
            maxLength={100} placeholder="Ej. 330 Ω, 10 µF o 5 V" disabled={enviando} />
          
          <ExistenciasProducto producto={p} disabled={enviando} />
        </div>
        
        <div className="formulario">
          <PrecioProducto precio={p.precio} disabled={enviando} />
          <DocumentoProducto actual={p.doc_tecnico_url} disabled={enviando} />
          {/* Una imagen opcional; seleccionar otra sustituye la actual al guardar. */}
          <ImagenProducto
            actual={p.imagen_url ?? p.imagen}
            disabled={enviando}
          />
          
          <label>
            <strong>Descripción del producto</strong>
            <textarea
              name="descripcion"
              defaultValue={p.descripcion ?? ""}
              disabled={enviando}
            />
          </label>
          <div className="producto-form-acciones">
            <Boton type="submit" cargando={enviando} disabled={enviando}>
              {enviando ? "Guardando..." : p.id ? "Guardar cambios" : "Añadir producto"}
            </Boton>
            <Boton type="button" disabled={enviando} onClick={() => navegar("Inventario")}>
              Cancelar
            </Boton>
          </div>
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

    </form>
  );
}
