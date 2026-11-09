import { useRef } from "react";
import { restringirUsuario, reactivarUsuario, cerrarSesionesUsuario, cambiarRolUsuario } from "../services/administracionUsuarios.js";

export const esAccionUsuarios = (nombre) => ["suspender-usuario", "baja-usuario", "confirmar-restriccion-usuario", "reactivar-usuario", "revocar-sesion", "cambiar-rol-usuario"].includes(nombre);

// Coordina navegación y escrituras administrativas; la autoridad real se comprueba en la API.
export function useAccionesUsuarios({ rol, navegar, aviso, actualizarCatalogo, actualizarDatos, cerrarIdentidad }) {
  const enCurso = useRef(false);

  return async function gestionar(nombre, datos) {
    if (rol !== "administrador") throw new Error("Solo el administrador puede gestionar usuarios.");
    
    if (["suspender-usuario", "baja-usuario"].includes(nombre)) {
      navegar("MotivoSuspensionBaja", { id: datos.registro, accion: nombre === "baja-usuario" ? "baja" : "suspender" });
      return;
    }

    if (enCurso.current) return;
    enCurso.current = true;

    try {
      let resultado;

      if (nombre === "cambiar-rol-usuario") {
        resultado = await cambiarRolUsuario(datos.registro, datos.rol);
        if (resultado.propio && resultado.cambiado) cerrarIdentidad();
        else await actualizarDatos();
        aviso(resultado.mensaje);
        return resultado;
      }

      if (nombre === "confirmar-restriccion-usuario") {
        const { registro, accion, motivo, dias } = datos;
        resultado = await restringirUsuario(registro, { accion, motivo, ...(accion === "suspender" ? { dias } : {}) });
      } 
      else if (nombre === "reactivar-usuario") resultado = await reactivarUsuario(datos.registro);
      else resultado = await cerrarSesionesUsuario(datos.registro);
      
      actualizarCatalogo();
      
      if (nombre === "confirmar-restriccion-usuario") navegar("DetalleUsuario", { id: datos.registro }, true);
      aviso(resultado.mensaje);
      
      return resultado;
    } finally { enCurso.current = false; }
  };
}
