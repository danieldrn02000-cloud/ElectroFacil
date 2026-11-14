import {
  esAccionReembolsos,
  useAccionesReembolsos,
} from "./useAccionesReembolsos.js"; //reembolso
import { esAccionPedidos, useAccionesPedidos } from "./useAccionesPedidos.js";
import { esAccionCarrito, useAccionesCarrito } from "./useAccionesCarrito.js";
import { cerrarMiSesion, iniciarSesion } from "../services/sesiones.js";
import { registrarCliente, confirmarRegistro } from "../services/usuarios.js";
import { confirmarSesion } from "../services/eventosSesion.js";
import {
  esAccionCatalogo,
  useAccionesCatalogo,
} from "./useAccionesCatalogo.js";
import {
  solicitarAltaUsuario,
  confirmarAltaUsuario,
  solicitarRecuperacion,
  verificarRecuperacion,
  cambiarPassword,
  restablecerPassword,
  cancelarRecuperacion,
} from "../services/cuentas.js";
import { reintentarNotificacion } from "../services/miscelaneos.js";
import {
  esAccionUsuarios,
  useAccionesUsuarios,
} from "./useAccionesUsuarios.js";

// Dependencias de aplicación: el archivo no accede a variables globales de App.
export function useAccion({
  onAccion,
  setSesion,
  setUsuario,
  navegar,
  aviso,
  rol,
  actualizarCatalogo,
  actualizarCarrito,
  actualizarPedidos,
  actualizarDatos,
}) {
  const gestionarReembolsos = useAccionesReembolsos({
    navegar,
    actualizarDatos,
    aviso,
  }); //reebolsos
  const gestionarPedidos = useAccionesPedidos({
    actualizarPedidos,
    aviso,
    navegar,
  });
  const gestionarCarrito = useAccionesCarrito({
    rol,
    actualizarCarrito,
    actualizarCatalogo,
    aviso,
    navegar,
  });

  //crea un objeto segun la funcion de use
  const gestionarCatalogo = useAccionesCatalogo({
    rol,
    actualizarCatalogo,
    navegar,
    aviso,
  });
  const gestionarUsuarios = useAccionesUsuarios({
    rol,
    actualizarCatalogo,
    actualizarDatos,
    navegar,
    aviso,
    cerrarIdentidad: () => {
      setSesion(null);
      setUsuario(null);
      navegar("IniciarSesion", null, true);
    },
  });
  // Finalización común para login explícito y login posterior al registro.
  function finalizarAutenticacion(resultado, perfil = {}, destino) {
    confirmarSesion();
    setSesion(resultado);
    setUsuario({
      registro: resultado.usuario_registro,
      rol: resultado.rol,
      nombre: perfil.nombre ?? "",
      apellidos: perfil.apellidos ?? "",
      correo: perfil.correo ?? "",
    });
    navegar(
      destino ?? (resultado.rol === "cliente" ? "Principal" : "Panel"),
      null,
      true,
    );
    return resultado;
  }

  async function autenticar(credenciales, perfil = {}) {
    const resultado = await iniciarSesion(credenciales); //esper comprobacion del backend
    return finalizarAutenticacion(resultado, perfil);
  }

  //aqui van los casos de uso
  async function accion(nombre, datos) {
    if (onAccion) {
      try {
        await onAccion(nombre, datos);
      } catch (error) {
        if (
          esAccionReembolsos(nombre) ||
          esAccionPedidos(nombre) ||
          esAccionCarrito(nombre) ||
          esAccionUsuarios(nombre) ||
          [
            "registrar",
            "confirmar-registro",
            "iniciar-sesion",
            "guardar-usuario",
            "recuperar-contrasena",
            "guardar-contrasena",
            "restablecer-contrasena",
            "reintentar-notificacion",
          ].includes(nombre) ||
          (esAccionCatalogo(nombre) && nombre.startsWith("guardar-"))
        )
          throw error;
        aviso("No se pudo completar la operación");
      }
      return;
    }

    if (esAccionReembolsos(nombre)) return gestionarReembolsos(nombre, datos); //reembolso
    if (esAccionPedidos(nombre)) return gestionarPedidos(nombre, datos);
    if (esAccionCarrito(nombre)) return gestionarCarrito(nombre, datos);
    if (esAccionUsuarios(nombre)) return gestionarUsuarios(nombre, datos);

    // si es accion de catalogo llama a gestionar catalogo y cacha errores
    if (esAccionCatalogo(nombre)) {
      //envia nombre y datos
      try {
        return await gestionarCatalogo(nombre, datos);
      } catch (error) {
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

      // Solo se guarda una solicitud pendiente; la cuenta se crea tras verificar el correo.
      case "registrar": {
        await registrarCliente(datos);
        navegar("CodigoRegistro");
        break;
      }
      case "confirmar-registro": {
        if (datos.flujo === "alta") {
          const resultado = await confirmarAltaUsuario(datos.codigo);
          actualizarCatalogo();
          navegar("Usuarios", null, true);
          aviso("Usuario creado. Se conserva tu sesión de administrador.");
          return resultado;
        }
        if (datos.flujo === "recuperacion") {
          await verificarRecuperacion(datos.codigo);
          navegar("ReestablecerContrasena", null, true);
          return;
        }
        const resultado = await confirmarRegistro(datos.codigo);
        finalizarAutenticacion(resultado, resultado);
        aviso("Cuenta verificada. Sesión iniciada.");
        return resultado;
      }

      case "guardar-usuario":
        await solicitarAltaUsuario(datos);
        navegar("CodigoRegistro", { flujo: "alta" });
        break;

      case "recuperar-contrasena":
        await solicitarRecuperacion(datos.registro);
        navegar("CodigoRegistro", { flujo: "recuperacion" });
        break;

      case "cambiar-contrasena":
        navegar("CambiarContrasena");
        break;

      case "guardar-contrasena": {
        const resultado = await cambiarPassword(datos);
        navegar("MiSesion", null, true);
        aviso(resultado.mensaje);
        return resultado;
      }

      case "restablecer-contrasena": {
        const resultado = await restablecerPassword(datos);
        finalizarAutenticacion(resultado, resultado, "Principal");
        aviso("Contraseña restablecida. Sesión iniciada.");
        return resultado;
      }

      case "cancelar-recuperacion":
        await cancelarRecuperacion();
        navegar("IniciarSesion", null, true);
        break;

      case "reintentar-notificacion": {
        const resultado = await reintentarNotificacion(datos.id);
        actualizarCatalogo();
        aviso(resultado.mensaje);
        return resultado;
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
      case "ver-pedidos-usuario":
      case "ver-reembolsos-usuario":
      case "aceptar-detalle-reembolso":
      case "aceptar-reembolso":
      case "denegar-reembolso":
      default:
        aviso("Esta operación aún no está disponible.");
    }
  }

  return accion;
}
