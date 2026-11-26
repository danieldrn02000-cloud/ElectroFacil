import Boton from "../../componentes/Boton.jsx";
import { useState } from "react";
import { formatearFecha } from "../../utils/formatearFecha.js";

// Lista y navegación de administración, sin mutaciones de usuarios.
export default function Usuarios({ usuarios = [], navegar }) {
  const [rol, setRol] = useState("");
  const [estado, setEstado] = useState("activo");
  const visibles = usuarios.filter(
    (u) =>
      (!rol || u.rol === rol) && (!estado || (u.estado ?? (u.activo ? "activo" : "suspendido")) === estado),
  );
  return (
    <section className="interfaz">
      <div className="encabezado filtros-operaciones">
        <h1>Usuarios</h1>
        <label className="campo"><span>Rol</span><select aria-label="Rol" value={rol} onChange={(e) => setRol(e.target.value)}><option value="">TODOS</option>{["cliente", "trabajador", "administrador"].map((r) => <option key={r} value={r}>{r.toUpperCase()}</option>)}</select></label>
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
                <b>Fecha de registro:</b>{" "}
                {formatearFecha(u.cuenta_creada_en ?? u.fecha)}
              </p>
              <p>
                <b>Sesión creada en:</b>{" "}
                {formatearFecha(u.sesion_creada_en ?? u.sesion)}
              </p>
            </div>
            <div>
              <p><b>Sesión cierra en: </b>{formatearFecha(u.expira_en ?? u.cierra)}</p>
              <p><b>Correo: </b>{u.correo}</p>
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
