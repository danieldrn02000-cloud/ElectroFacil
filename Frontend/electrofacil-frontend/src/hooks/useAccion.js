import { cerrarMiSesion, iniciarSesion } from "../services/sesiones.js";
import { registrarCliente } from "../services/usuarios.js";
import { confirmarSesion } from "../services/eventosSesion.js";
import { esAccionCatalogo, useAccionesCatalogo } from "./useAccionesCatalogo.js";

// Dependencias de aplicación: el archivo no accede a variables globales de App.
export function useAccion({
  onAccion, setSesion, setUsuario, navegar, aviso, rol, actualizarCatalogo,
}) {
  //crea un objeto segun la funcion de use 
  const gestionarCatalogo = useAccionesCatalogo({ rol, actualizarCatalogo, navegar, aviso });
  // Finalización común para login explícito y login posterior al registro.
  async function autenticar(credenciales, perfil = {}) {
    const resultado = await iniciarSesion(credenciales);  //esper comprobacion del backend   
    confirmarSesion();
    setSesion(resultado);
    setUsuario({
      registro: resultado.usuario_registro,
      rol: resultado.rol,
      nombre: perfil.nombre ?? "",
      apellidos: perfil.apellidos ?? "",
      correo: perfil.correo ?? "",
    });
    navegar(resultado.rol === "cliente" ? "Principal" : "Panel", null, true);
    return resultado;
  }

  //aqui van los casos de uso
  async function accion(nombre, datos) {
    if (onAccion) {
      try {
        await onAccion(nombre, datos);
      } catch (error) {
        if (nombre === "registrar" || nombre === "iniciar-sesion" || (esAccionCatalogo(nombre) && nombre.startsWith("guardar-"))) throw error;
        aviso("No se pudo completar la operación");
      }
      return;
    }

    // si es accion de catalogo llama a gestionar catalogo y cacha errores
    if (esAccionCatalogo(nombre)) {
      //envia nombre y datos
      try { return await gestionarCatalogo(nombre, datos); }
      catch (error) {
        if (nombre.startsWith("guardar-")) throw error;
        aviso(error.message || "No se pudo completar la operación.");
        return;
      }
    }

    switch (nombre) {
      // Autenticación: espera confirmación del backend antes de navegar.
      case "iniciar-sesion": {
        await autenticar(datos);
        break;
      }

      // Registro seguido de autenticación real; nunca navegar antes de confirmar.
      case "registrar": {
        await registrarCliente(datos);
        try {
          await autenticar(
            {
              usuario_registro: datos.registro,
              password: datos.password_hash
            },
            datos,
          );
        } catch (error) {
          const fallo = new Error(
            `Tu cuenta se creó, pero no pudimos iniciar sesión. ${error.message || "Inténtalo desde el inicio de sesión."}`,
          );
          fallo.cuentaCreada = true;
          throw fallo;
        }
        aviso("Cuenta creada. Sesión iniciada.");
        break;
      }

      case "cerrar-sesion":
        try {
          await cerrarMiSesion();
          setSesion(null);
          setUsuario(null);
          navegar("Acceso", null, true);
        } catch (error) {
          aviso(error.message || "No se pudo cerrar la sesión.");
        }
        break;

      // Las interfaces conservan sus acciones; no se simulan escrituras locales.
      // Cada módulo se habilitará cuando tenga su servicio real correspondiente.
      case "guardar-usuario":
      case "baja-usuario":
      case "ver-pedidos-usuario":
      case "ver-reembolsos-usuario":
      case "reintentar-notificacion":
      case "aceptar-detalle-reembolso":
      case "pedido-listo":
      case "aceptar-reembolso":
      case "denegar-reembolso":
      case "revocar-sesion":
      case "suspender-usuario":
      case "anadir-carrito":
      // Compatibilidad con la acción emitida por la pantalla del mostrador.
      case "anadir-pedido-fisico":
      case "añadir-pedido-fisico":
      case "cambiar-cantidad":
      case "quitar-carrito":
      case "confirmar-pedido":
      default:
        aviso("Esta operación aún no está disponible.");
    }
  }

  return accion;
}
