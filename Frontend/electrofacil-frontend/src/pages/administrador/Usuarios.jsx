import Boton from "../../componentes/Boton.jsx";
import { useState } from "react";
import { formatearFecha } from "../../utils/formatearFecha.js";

// Lista y navegación de administración, sin mutaciones de usuarios.
export default function Usuarios({ usuarios = [], navegar }) {
  const [estado, setEstado] = useState("activo");
  const visibles = usuarios.filter(
    (u) =>
      !estado || (u.estado ?? (u.activo ? "activo" : "suspendido")) === estado,
  );
  return (
    <section className="interfaz">
      <div className="encabezado filtros-operaciones">
        <h1>Usuarios</h1>
        <label className="campo">
          <span>Estado</span>
          <select
            aria-label="Estado"
            value={estado}
            onChange={(e) => setEstado(e.target.value)}
          >
            <option value="activo">ACTIVO</option>
            <option value="suspendido">SUSPENDIDO</option>
            <option value="baja">BAJA</option>
            <option value="">TODOS</option>
          </select>
        </label>
        <Boton onClick={() => navegar("AnadirUsuario")}>
          Añadir nuevo usuario
        </Boton>
      </div>

      <div
        className="lista operaciones-lista"
        tabIndex={0}
        role="region"
        aria-label="Usuarios"
      >

        {visibles.map((u) => (
          <article className="fila" key={u.id ?? u.registro}>
            <div className="identificador">{u.registro}</div>
            <div>
              <strong>
                {u.nombre} {u.apellidos}
              </strong>
              <p>
                Fecha de registro:{" "}
                {formatearFecha(u.cuenta_creada_en ?? u.fecha)}
              </p>
              <p>
                Sesión creada en:{" "}
                {formatearFecha(u.sesion_creada_en ?? u.sesion)}
              </p>
            </div>
            <div>
              <p>Sesión cierra en: {formatearFecha(u.expira_en ?? u.cierra)}</p>
              <p>{u.correo}</p>
              <Boton
                onClick={() =>
                  navegar("DetalleUsuario", { id: u.id ?? u.registro })
                }
              >
                Administrar
              </Boton>
            </div>
          </article>
        ))}
        
        {!visibles.length && (
          <p className="estado-lista">No hay usuarios para mostrar.</p>
        )}
      </div>
    </section>
  );
}
