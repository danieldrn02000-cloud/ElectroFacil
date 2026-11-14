import {
  solicitarReembolso,
  cancelarReembolso,
} from "../services/reembolsosCliente.js"; //importa consultas al back

//verifica que sea una accion de reembolso
export const esAccionReembolsos = (nombre) =>
  ["solicitar-reembolso", "cancelar-reembolso-cliente"].includes(nombre);

// Actualizar las proyecciones antes de mostrar la confirmación o terminar la cancelación.
export function useAccionesReembolsos({ navegar, actualizarDatos, aviso }) {
  return async (nombre, datos) => {
    //solicitud de reembolso
    if (nombre === "solicitar-reembolso") {
      const resultado = await solicitarReembolso(datos);
      // La confirmación resuelve su ID con la colección actual, incluso sin cambiar de recursos.
      try {
        await actualizarDatos();
      } catch {
        throw new Error(
          "La solicitud se guardó, pero no se pudo actualizar la vista. Vuelve a intentar el envío para recuperar la misma solicitud.",
        );
      }
      
      navegar("solicitudRealizada", resultado, true);
      return resultado;
    }

    const resultado = await cancelarReembolso(datos.id);
    try {
      await actualizarDatos();
    } catch {
      throw new Error(
        "La solicitud se canceló, pero no se pudo actualizar la vista. Reintenta la actualización de datos.",
      );
    }
    aviso("Solicitud de reembolso cancelada.");
    return resultado;
  };
}
