// Presentación del límite: aviso a partir del séptimo rechazo y reloj de bloqueo.
export default function AvisoIntentos({
  bloqueado,
  segundosRestantes,
  intentosRestantes,
}) {
  //Se oculta si no hay bloqueo y todavia quedan más de tres intengos
  if (!bloqueado && intentosRestantes > 3) return null;
  //calcula minutos para imprimirlos, por ejemplo: si quedan 125 segundos - 125/60 y floor lo redondea a 2, y padStart lo presenta como "02"
  const minutos = String(Math.floor(segundosRestantes / 60)).padStart(2, "0");
  const segundos = String(segundosRestantes % 60).padStart(2, "0"); //calcula segundos

  return (
    <p className="aviso-intentos" role="status">
      {bloqueado
        ? `Alcanzaste 10 intentos fallidos. Podrás volver a intentarlo en ${minutos}:${segundos}.`
        : `Te ${intentosRestantes === 1 ? "queda 1 intento" : `quedan ${intentosRestantes} intentos`} antes de bloquear el inicio de sesión durante 2 minutos.`}
    </p>
  );
}
