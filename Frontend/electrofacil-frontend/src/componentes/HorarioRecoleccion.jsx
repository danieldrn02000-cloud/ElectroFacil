import { useEffect, useState } from "react";
import { formatearFechaCalendario } from "../utils/formatearFecha.js";
import Boton from "./Boton.jsx";
import { useHorariosRecoleccion } from "../hooks/useHorariosRecoleccion.js";

// El servidor comprueba de nuevo fecha y capacidad al crear el pedido.
export default function HorarioRecoleccion({ onChange }) {
  const { datos, recibido, error, cargando, refrescar } =
    useHorariosRecoleccion(true);
  const [fecha, setFecha] = useState("");
  const [hora, setHora] = useState("");
  const [reloj, setReloj] = useState(() => Date.now());

  function revisarHorarios() {
    setReloj(Date.now());
    refrescar();
  }
  // El reloj del servidor avanza con el tiempo transcurrido en esta pantalla.
  const ahora = datos
    ? Date.parse(datos.ahora) + Math.max(0, reloj - recibido)
    : 0;
  const zona = datos?.ahora.slice(-6);

  const fechas = (datos?.fechas ?? [])
    .map((f) => ({
      ...f,
      horas: f.horas.filter(
        (h) => Date.parse(`${f.fecha}T${h}:00${zona}`) > ahora + 10 * 60 * 1000,
      ),
    }))
    .filter((f) => f.horas.length);

  const fechaActual = fechas.some((f) => f.fecha === fecha) ? fecha : "";
  const horas = fechas.find((f) => f.fecha === fechaActual)?.horas ?? [];
  const horaActual = horas.includes(hora) ? hora : "";

  useEffect(() => {
    onChange(
      fechaActual && horaActual ? `${fechaActual}T${horaActual}:00${zona}` : "",
    );
  }, [fechaActual, horaActual, zona, onChange]);
  return (
    <fieldset className="horario-recoleccion">
      <legend>Programa horario de recolección</legend>
      <p>
        Lunes a viernes, de 8:00 a 17:00, en franjas de 10 minutos. Hora de
        Ciudad de México.
      </p>

      {cargando && <p role="status">Cargando horarios…</p>}
      {error ? (
        <p role="alert">{error}</p>
      ) : (
        datos && (
          <>
            <label>
              Fecha de recolección
              <select
                onFocus={revisarHorarios}
                aria-label="Fecha de recolección"
                value={fechaActual}
                onChange={(e) => {
                  setReloj(Date.now());
                  setFecha(e.target.value);
                  setHora("");
                }}
              >
                <option value="">Elige una fecha</option>
                {fechas.map((f) => (
                  <option key={f.fecha} value={f.fecha}>
                    {formatearFechaCalendario(f.fecha)}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Hora de recolección
              <select
                onFocus={revisarHorarios}
                aria-label="Hora de recolección"
                value={horaActual}
                disabled={!fechaActual}
                onChange={(e) => {
                  setReloj(Date.now());
                  setHora(e.target.value);
                }}
              >
                <option value="">Elige un horario</option>
                {horas.map((h) => (
                  <option key={h} value={h}>
                    {h}
                  </option>
                ))}
              </select>
            </label>

            {!fechas.length && <p>No hay horarios disponibles.</p>}
          </>
        )
      )}
      <Boton type="button" disabled={cargando} onClick={refrescar}>
        Actualizar horarios
      </Boton>
    </fieldset>
  );
}
