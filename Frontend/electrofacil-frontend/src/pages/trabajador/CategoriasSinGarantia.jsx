import { useRef, useState } from "react";
import Boton from "../../componentes/Boton.jsx";

// La selección solo contiene categorías reales aún no excluidas; el servidor vuelve a validarlas.
export default function CategoriasSinGarantia({
  categorias = [],
  categoriasSinGarantia = [],
  navegar,
  accion,
  cargandoCategorias,
  errorCategorias,
  reintentarCategorias,
}) {
  const [abierto, setAbierto] = useState(false),
    [seleccion, setSeleccion] = useState("");
  const [enviando, setEnviando] = useState(false),
    [error, setError] = useState("");
  const bloqueo = useRef(false);
  const disponibles = categorias.filter(
    (c) => !categoriasSinGarantia.some((e) => e.categoria_id === c.id),
  );
  
  async function agregar(e) {
    e.preventDefault();
    if (bloqueo.current) return;
    bloqueo.current = true;
  
    setEnviando(true);
    setError("");
    try {
      await accion("agregar-categoria-sin-garantia", {
        categoria_id: Number(seleccion),
      });
      setAbierto(false);
      setSeleccion("");
    } catch (e) {
      setError(e.message);
    } finally {
      bloqueo.current = false;
      setEnviando(false);
    }
  }
  return (
    <section className="categorias-garantia-personal">
      <div className="encabezado">
        <h1>Lista de categorías sin garantía</h1>
        <Boton onClick={() => navegar("Reembolsos")}>Regresar</Boton>
        <Boton onClick={() => setAbierto(!abierto)} disabled={enviando}>
          Añadir nueva categoría
        </Boton>
      </div>
      
      {abierto && (
        <form className="agregar-exclusion" onSubmit={agregar}>
          {cargandoCategorias && <p role="status">Cargando categorías…</p>}
          {errorCategorias && (
            <div>
              <p role="alert">No se pudo cargar el catálogo de categorías.</p>
              <Boton type="button" onClick={reintentarCategorias}>
                Reintentar categorías
              </Boton>
            </div>
          )}
      
          <label>
            Categoría
            <select
              required
              aria-label="Categoría sin garantía"
              value={seleccion}
              disabled={
                enviando || cargandoCategorias || Boolean(errorCategorias)
              }
              onChange={(e) => setSeleccion(e.target.value)}
            >
              <option value="">Selecciona una categoría</option>
              {disponibles.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.nombre}
                </option>
              ))}
            </select>
          </label>
          {!disponibles.length && <p>No hay más categorías para añadir.</p>}
          {error && (
            <p className="error-formulario" role="alert">
              {error}
            </p>
          )}
          <Boton
            type="submit"
            cargando={enviando}
            disabled={!seleccion || enviando}
          >
            Añadir categoría
          </Boton>
        </form>
      )}
      {categoriasSinGarantia.map((c) => (
        <article
          className="categoria-sin-garantia categoria-sin-garantia-personal"
          key={c.id}
        >
          <strong>{c.nombre}</strong>
          <Boton
            className="reembolso-cancelar"
            onClick={() => accion("eliminar-categoria-sin-garantia", c)}
          >
            Eliminar
          </Boton>
        </article>
      ))}
      {!categoriasSinGarantia.length && (
        <p>No hay categorías registradas sin garantía.</p>
      )}
      
    </section>
  );
}
