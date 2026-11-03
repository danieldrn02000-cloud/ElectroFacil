import { useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import EstadoNotificacion from "../../componentes/notificaciones/EstadoNotificacion.jsx";
import { formatearFecha } from "../../utils/formatearFecha.js";

// El error y el reintento solo aparecen cuando la notificación tiene un error registrado.
export default function DetalleNotificacion({ seleccion: notificacion, navegar, accion }) {
  const [error, setError] = useState("");
  const tieneError = Boolean(notificacion.error?.trim());
  async function reintentar() {
    setError("");
    try { await accion("reintentar-notificacion", { id: notificacion.id }); }
    catch (fallo) { setError(fallo.message || "No se pudo reintentar el envío."); }
  }
  return <section className="interfaz notificaciones-pagina">
    <div className="encabezado"><h1>Detalles de notificación</h1><Boton onClick={() => navegar("Notificaciones")}>Volver al historial</Boton></div>
    <h2 className="notificacion-destinatario">Destinatario: {notificacion.destinatario}</h2>
    <div className="tarjeta-registro notificacion-tarjeta notificacion-detalle">
      <dl className="notificacion-datos">
        <div><dt>Enviado en:</dt><dd>{formatearFecha(notificacion.enviado_en)}</dd></div>
        <div><dt>Estado:</dt><dd><EstadoNotificacion estado={notificacion.estado} /></dd></div>
        <div><dt>Intentos de envío:</dt><dd>{notificacion.intentos}</dd></div>
        <div><dt>Creado en:</dt><dd>{formatearFecha(notificacion.creado_en)}</dd></div>
        <div><dt>Último intento en:</dt><dd>{formatearFecha(notificacion.ultimo_intento_en)}</dd></div>
        <div><dt>Tipo:</dt><dd>{notificacion.tipo}</dd></div>
        {tieneError && <div className="notificacion-error"><dt>Error:</dt><dd>{notificacion.error}</dd></div>}
      </dl>
      {tieneError && <Boton className="notificacion-accion" onClick={reintentar} disabled={notificacion.estado !== "fallido" || notificacion.intentos >= 5}>Reintentar envío</Boton>}
    </div>
    {error && <p className="error-formulario" role="alert">{error}</p>}
  </section>;
}
