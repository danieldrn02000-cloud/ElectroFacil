import { listarLectura } from "./lecturas.js";

// Lecturas de comunicación y documentos existentes; no generan ni envían registros.
export const obtenerNotificaciones = (opciones) => listarLectura("notificaciones", opciones);
export const obtenerInformes = (opciones) => listarLectura("informes", opciones);
