//funcion universal de recoleccion de errores:
//se recibe contenido de la respuesta del back y su estado HTTP. Además un mensaje predeterminado
export function obtenerMensajeError(contenido, estado, MensajePredeterminado = "No se pudo completar la operación") {
    if(estado >= 500){
        return "Ocurrio un error en el servidor. Intentalo nuevamente"
    }
    //se obtiene el detalle del error
    const detail = contenido?.detail;
  if (detail && typeof detail.mensaje === "string") return detail.mensaje;
  // HTTPException de FastAPI: {"detail": "Mensaje"}
  if (typeof detail === "string") {
    return detail;
  }

  // Validación de FastAPI: {"detail": [{loc: [...], msg: "..."}]}
  if (Array.isArray(detail) && estado === 422) {
    const mensajes = detail.map((error)=>{
        const campo = error.loc?.slice(1).join(".") ||"Formulario";
        return `${campo}: ${error.msg}`;
    });
    return mensajes.join(" ") || MensajePredeterminado;
  }

  return MensajePredeterminado;
}
