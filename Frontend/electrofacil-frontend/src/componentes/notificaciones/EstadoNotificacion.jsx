const ESTADOS = { pendiente: "Pendiente", fallido: "Fallido", enviado: "Enviado" };

// El nombre acompaña siempre al color para que el estado no dependa solo de la vista.
export default function EstadoNotificacion({ estado }) {
  return <span className="estado-notificacion" data-estado={estado}>{ESTADOS[estado] ?? "Sin estado"}</span>;
}
