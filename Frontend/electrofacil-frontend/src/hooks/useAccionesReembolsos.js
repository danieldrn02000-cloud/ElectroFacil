import {
  solicitarReembolso,
  cancelarReembolso,
} from "../services/reembolsosCliente.js"; //importa consultas al back
import { decidirReembolso, finalizarReembolso, agregarCategoriaSinGarantia, eliminarCategoriaSinGarantia } from '../services/reembolsosPersonal.js';

//verifica que sea una accion de reembolso
export const esAccionReembolsos = (nombre) =>
  ['solicitar-reembolso', 'cancelar-reembolso-cliente', 'decidir-reembolso', 'finalizar-reembolso', 'agregar-categoria-sin-garantia', 'eliminar-categoria-sin-garantia'].includes(nombre);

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

    let resultado;
    if (nombre === 'decidir-reembolso') resultado = await decidirReembolso(datos);
    else if (nombre === 'finalizar-reembolso') resultado = await finalizarReembolso(datos);
    else if (nombre === 'agregar-categoria-sin-garantia') resultado = await agregarCategoriaSinGarantia(datos.categoria_id);
    else if (nombre === 'eliminar-categoria-sin-garantia') resultado = await eliminarCategoriaSinGarantia(datos.id);
    else resultado = await cancelarReembolso(datos.id);
    try {
      await actualizarDatos();
    } catch {
      throw new Error(
        'El cambio se guardó, pero no se pudo actualizar la vista. Reintenta la actualización de datos.',
      );
    }
    if (nombre === 'decidir-reembolso') aviso(resultado.estado_solicitud === 'denegado' ? 'Solicitud denegada. Se enviará el motivo por correo.' : resultado.metodo_devolucion === 'efectivo' ? 'Solicitud aprobada. El cliente recibirá su código para cobrar en mostrador.' : 'Solicitud aprobada. La devolución en línea queda pendiente.');
    else if (nombre === 'finalizar-reembolso') aviso('Reembolso finalizado. Devolución en efectivo registrada.');
    else aviso(nombre === 'cancelar-reembolso-cliente' ? 'Solicitud de reembolso cancelada.' : 'Lista de categorías sin garantía actualizada.');
    return resultado;
  };
}
