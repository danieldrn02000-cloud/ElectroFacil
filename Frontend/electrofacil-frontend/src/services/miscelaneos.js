import { listarLectura } from "./lecturas.js";
import { peticion } from "./clienteHttp.js";

export const reintentarNotificacion = (id) => peticion(`/notificaciones/${encodeURIComponent(id)}/reintentar`, { method: "PATCH" }, "No se pudo reintentar el envío.");

// Lecturas de comunicación y documentos existentes; no generan ni envían registros.
export const obtenerNotificaciones = (opciones) => listarLectura("notificaciones", opciones);
export const obtenerInformes = (opciones) => listarLectura("informes", opciones);
