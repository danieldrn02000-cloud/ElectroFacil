// Presentación del límite: aviso a partir del séptimo rechazo y reloj de bloqueo.
export default function AvisoIntentos({ bloqueado, segundosRestantes, intentosRestantes }) {
  if (!bloqueado && intentosRestantes > 3) return null;
  const minutos = String(Math.floor(segundosRestantes / 60)).padStart(2, "0");
  const segundos = String(segundosRestantes % 60).padStart(2, "0");

  return (
    <p className="aviso-intentos" role="status">
      {bloqueado
        ? `Alcanzaste 10 intentos fallidos. Podrás volver a intentarlo en ${minutos}:${segundos}.`
        : `Te ${intentosRestantes === 1 ? "queda 1 intento" : `quedan ${intentosRestantes} intentos`} antes de bloquear el inicio de sesión durante 2 minutos.`}
    </p>
  );
}
