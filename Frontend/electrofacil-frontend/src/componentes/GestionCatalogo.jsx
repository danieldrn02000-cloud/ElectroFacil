import Boton from "./Boton.jsx";
import { useState } from "react";

// Listas de administración: filtrar activos/inactivos sin mezclar reglas con el transporte.
export default function GestionCatalogo({
  categorias,
  productos,
  navegar,
  accion,
}) {
  const [estado, setEstado] = useState("activos");
  
  function visible(activo) {
    return estado === "todos" || (estado === "activos" ? activo : !activo);
  }
  
  return (
    <section className="gestion-catalogo">
      <label className="campo">
        <span>Estado del catálogo</span>
        <select
          aria-label="Estado del catálogo"
          value={estado}
          onChange={(e) => setEstado(e.target.value)}
        >
          <option value="activos">Activos</option>
          <option value="inactivos">Inactivos</option>
          <option value="todos">Todos</option>
        </select>
      </label>
  
      <div className="dos-columnas">
        {[
          {
            tipo: "categoria",
            titulo: "Categorías",
            filas: categorias,
            activo: "activa",
            pagina: "AnadirCategoria",
          },
          {
            tipo: "producto",
            titulo: "Productos",
            filas: productos,
            activo: "activo",
            pagina: "AnadirProducto",
          },
        ].map((grupo) => {
          const filas = grupo.filas.filter((r) => visible(r[grupo.activo]));
          return (
            <section key={grupo.tipo}>
              <h2>{grupo.titulo}</h2>
              <div
                className="lista"
                role="region"
                aria-label={`Administrar ${grupo.titulo.toLowerCase()}`}
                tabIndex={0}
              >
                {filas.map((r) => (
                  <article className="tarjeta-registro" key={r.id}>
                    <strong>{r.nombre}</strong>
                    <p>{r[grupo.activo] ? "Activo" : "Inactivo"}</p>
                    <div className="acciones">
                      <Boton onClick={() => navegar(grupo.pagina, r)}>
                        Editar
                      </Boton>
                      <Boton
                        disabled={!r[grupo.activo]}
                        onClick={() => accion(`eliminar-${grupo.tipo}`, r)}
                      >
                        Eliminar
                      </Boton>
                    </div>
                  </article>
                ))}
                {!filas.length && <p>No hay registros para este filtro.</p>}
              </div>
            </section>
          );
        })}
      </div>
    </section>
  );
}
