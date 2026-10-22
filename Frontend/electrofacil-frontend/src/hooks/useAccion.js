import { iniciarSesion } from "../services/sesiones.js";
import { registrarCliente } from "../services/usuarios.js";

//aqui van los casos de uso
export async function accion(nombre, datos, onAccion=null) {
  if (onAccion) {
    try {
      await onAccion(nombre, datos);
    } catch (error) {
      if (nombre === "registrar" || nombre === "iniciar-sesion") throw error;
      aviso("No se pudo completar la operación");
    }
    return;
  }

  switch (nombre) {
    // Autenticación: espera confirmación del backend antes de navegar.
    case "iniciar-sesion": {
      const resultado = await iniciarSesion(datos);
      setSesion(resultado);
      setUsuario({ registro: resultado.usuario_registro, rol: resultado.rol });
      navegar(resultado.rol === "cliente" ? "Principal" : "Panel", null, true);
      break;
    }

    case "registrar":
      await registrarCliente(datos);
      navegar("IniciarSesion", null, true);
      aviso("Cuenta creada. Ya puedes iniciar sesión.");
      break;

    case "cerrar-sesion":
      navegar("Acceso");
      break;

    case "guardar-categoria": {
      const c = {
        id: datos.id || Math.max(0, ...categorias.map((x) => x.id)) + 1,
        nombre: datos.nombre.trim(),
      };
      if (!c.nombre) {
        aviso("Escribe un nombre.");
        break;
      }
      setCategorias((lista) =>
        datos.id ? lista.map((x) => (x.id === c.id ? c : x)) : [...lista, c],
      );
      navegar("Principal");
      break;
    }

    case "guardar-producto": {
      const anterior = productos.find((x) => x.id === datos.id);
      const p = {
        ...datos,
        id: datos.id || Math.max(0, ...productos.map((x) => x.id)) + 1,
        categoria_id: Number(datos.categoria_id),
        precio: Number(datos.precio),
        stock: Number(datos.stock),
        porcentaje: Number(datos.porcentaje),
        estado: anterior?.estado || "Disponible",
        imagen: datos.imagen?.size
          ? URL.createObjectURL(datos.imagen)
          : anterior?.imagen || "",
      };
      if (!p.nombre.trim()) {
        aviso("Escribe un nombre.");
        break;
      }
      setProductos((lista) =>
        datos.id ? lista.map((x) => (x.id === p.id ? p : x)) : [...lista, p],
      );
      navegar("Producto", p);
      break;
    }

    case "eliminar-categoria":
      if (productos.some((p) => p.categoria_id === datos.id)) {
        aviso("Esta categoría todavía tiene productos.");
        break;
      }
      if (window.confirm("¿Eliminar esta categoría de prueba?")) {
        setCategorias((lista) => lista.filter((x) => x.id !== datos.id));
        navegar("Principal");
      }
      break;

    case "eliminar-producto":
      if (window.confirm("¿Eliminar este producto de prueba?")) {
        setProductos((lista) => lista.filter((x) => x.id !== datos.id));
        navegar("Principal");
      }
      break;

    case "pedido-listo":
      actualizarPedido(datos, {
        estado: "listo",
        listo: new Date().toLocaleString("es-MX"),
      });
      aviso("Estado actualizado solo en la demostración.");
      break;

    case "aceptar-reembolso":
    case "denegar-reembolso": {
      const estado = nombre === "aceptar-reembolso" ? "aprobado" : "denegado";
      setReembolsos((lista) =>
        lista.map((x) => (x.id === datos.id ? { ...x, estado } : x)),
      );
      setSeleccion({ ...datos, estado });
      aviso(`Reembolso ${estado} en la demostración; no se ha movido dinero.`);
      break;
    }

    case "revocar-sesion":
      setUsuarios((lista) =>
        lista.map((x) => (x.id === datos.id ? { ...x, sesion: null } : x)),
      );
      break;

    case "suspender-usuario":
      setUsuarios((lista) =>
        lista.map((x) => (x.id === datos.id ? { ...x, activo: !x.activo } : x)),
      );
      break;

    case "anadir-carrito":
    case "añadir-pedido-fisico":
      const setDestino =
        nombre === "anadir-carrito" ? setCarritoCliente : setCarritoTrabajador;
      setDestino((lista) => {
        const anterior = lista.find((item) => item.id === datos.id);
        if (anterior)
          return lista.map((item) =>
            item.id === datos.id
              ? { ...item, cantidad: Math.min(item.stock, item.cantidad + 1) }
              : item,
          );
        return datos.stock > 0 ? [...lista, { ...datos, cantidad: 1 }] : lista;
      });
      aviso(
        datos.stock > 0
          ? "Producto añadido al carrito de prueba."
          : "Este producto no tiene existencias.",
      );
      break;
    default:
      aviso(
        `Acción «${nombre}»: pendiente de conectar al backend${["ver-carrito", "cambiar-contrasena", "ver-qr"].includes(nombre) ? " y sin pantalla propia en el PDF" : ""}.`,
      );
  }
}
