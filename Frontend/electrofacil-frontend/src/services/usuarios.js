//se obtiene api_url del .env
import { obtenerMensajeError} from "../utils/obtenerMensajeError.js";
const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

export async function registrarCliente(datos) {
  let respuesta;

  //intento de conexion al backend, se envia datos que es un arreglo de los valores recolectados en el formulario
  try {
    respuesta = await fetch(`${API_URL}/usuarios/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(datos),
    });
  } catch {
    throw new Error(
      "No se pudo conectar con el servidor. Revisa tu conexión.",
    );
  }

  const contenido = await respuesta.json().catch(() => null);

  if (!respuesta.ok) {
    throw new Error(obtenerMensajeError(contenido, respuesta.status, "No se pudo crear la cuenta"));
  }

  return contenido;
}