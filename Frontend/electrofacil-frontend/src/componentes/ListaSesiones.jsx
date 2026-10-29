import { formatearFecha } from "../utils/formatearFecha.js";

// Historial de sesiones público: no contiene tokens ni permite escrituras desde esta lista.
export default function ListaSesiones({ sesiones = [], registro }) {
  const propias = sesiones.filter((s) => s.usuario_registro === registro);
  return (
    <section>
      <h2>Sesiones del usuario</h2>
      <div
        className="lista sesiones-lista"
        tabIndex={0}
        aria-label="Historial de sesiones"
      >

        {propias.map((s) => (
          <article className="tarjeta-registro" key={s.id}>
            <p>
              Sesión #{s.id} · {s.tipo_sesion}
            </p>
            <p>Creada: {formatearFecha(s.creado_en)}</p>
            <p>Última actividad: {formatearFecha(s.ultima_actividad_en)}</p>
            <p>Expira: {formatearFecha(s.expira_en)}</p>
            <p>Estado: {s.estadoSesion}</p>
          </article>
        ))}
        
        {!propias.length && <p>No hay sesiones para mostrar.</p>}
      </div>
    </section>
  );
}
