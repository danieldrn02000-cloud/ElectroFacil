// Opción accesible para equipos compartidos; su duración la controla el backend.
export default function OpcionSesionTemporal({ disabled }) {
  return (
    <div className="sesion-temporal">
      <p>¿Estás usando un equipo que no es tuyo?</p>
      <label htmlFor="sesion-temporal">
        <span>Activa el inicio de sesión temporal:</span>
        <input
          id="sesion-temporal"
          name="temporal"
          type="checkbox"
          disabled={disabled}
          aria-describedby="sesion-temporal-ayuda"
        />
      </label>
      <small id="sesion-temporal-ayuda">Se cierra tras 15 minutos sin actividad.</small>
    </div>
  );
}
