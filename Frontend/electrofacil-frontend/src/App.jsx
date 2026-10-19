import { useState } from "react";
import SideBar from "./componentes/barras/SideBar.jsx";
import TopBar from "./componentes/barras/TopBar.jsx";

import { registrarCliente } from "./services/usuarios.js";"./services/usuarios.js"
import{
  vistasCliente, vistasTrabajador, vistasAdministrador
} from "./app/vistas.js";

//datos de prueba
import {
  categoriasIniciales,
  productosIniciales,
  pedidosIniciales,
  reembolsosIniciales,
  usuariosIniciales,
} from "./mocks/datos.js";


export default function App({ onAccion, informes = [] }) {
  //const parametro = new URLSearchParams(window.location.search).get("rol");
  const parametro = new URLSearchParams(window.location.search).get("rol");
  const rol = ["trabajador", "administrador"].includes(parametro) ? parametro : "cliente";

  //gestor de paginas, si es cliente se manda a acceso
  //cambiar mas adelante a que si el usuario tiene sesion se mande directamente a principal
  const [pagina, setPagina] = useState(
    rol === "cliente" ? "Acceso" : "Panel", 
  );

  //estados de información
  const [seleccion, setSeleccion] = useState(null);
  const [abierta, setAbierta] = useState(true);
  const [busqueda, setBusqueda] = useState("");
  const [categorias, setCategorias] = useState(categoriasIniciales);
  const [productos, setProductos] = useState(productosIniciales);
  const [pedidos, setPedidos] = useState(pedidosIniciales);
  const [reembolsos, setReembolsos] = useState(reembolsosIniciales);
  const [usuarios, setUsuarios] = useState(usuariosIniciales);
  const [usuario, setUsuario] = useState({
    ...usuariosIniciales[0],
    apellidos: "",
  });
  const [carritoCliente, setCarritoCliente] = useState([]);
  const [carritoTrabajador, setCarritoTrabajador] = useState([]);
  const [mensaje, setMensaje] = useState("");

  //movimientos de prueba
  const [movimientos] = useState(
    [1, 2].map((id) => ({
      id,
      evento: "pedido",
      fecha: "2026-10-13 10:00",
      fisico: 0,
      reservado: 2,
      pedido: id,
      anterior: 20,
      actual: 20,
    })),
  );

  const aviso = (texto) => setMensaje(texto);

  //navegar tiene dos parametros: destino y dato(que es opcional)
  function navegar(destino, dato = null) {
    //se vacian mensaje y busqueda
    setMensaje("");
    setBusqueda("");

    //si hay dato se selecciona, por ejemplo un producto o categoria
    setSeleccion(dato);
    //Pagina toma el valor de destino
    setPagina(destino);
    setAbierta(destino !== "Categoria");
  }

  //actualizar pedido recibe p y cambios
  function actualizarPedido(p, cambios) {
    //se revisa y si hay cambios se actualiza, si no se sigue
    setPedidos((lista) =>
      lista.map((x) => (x.id === p.id ? { ...x, ...cambios } : x)),
    );
    setSeleccion({ ...p, ...cambios });
  }

  //configuracion de carrito
  const setCarrito =
    rol === "cliente" ? setCarritoCliente : setCarritoTrabajador;
  const items = rol === "cliente" ? carritoCliente : carritoTrabajador;

  function cambiarCantidad(id, delta) {
    setCarrito((lista) =>
      lista.map((item) =>
        item.id === id
          ? {
              ...item,
              cantidad: Math.max(
                1,
                Math.min(item.stock, item.cantidad + delta),
              ),
            }
          : item,
      ),
    );
  }

  function quitar(id) {
    setCarrito((lista) => lista.filter((item) => item.id !== id));
  }

  function confirmarPedido(datos) {
    if (!items.length) return;
    const pedido = {
      id: Math.max(0, ...pedidos.map((p) => p.id)) + 1,
      fecha: new Date().toLocaleDateString("en-CA"),
      estado: "pendiente",
      pago: "pendiente",
      metodo: datos.metodo,
      horario: datos.fecha ? `${datos.fecha} ${datos.hora}` : null,
      listo: "—",
      limite: "—",
      entregado: "—",
      detalles: items.map((item) => ({
        id: item.id,
        nombre: item.nombre,
        imagen: item.imagen,
        cantidad: item.cantidad,
        subtotal: item.precio * item.cantidad,
      })),
      total: items.reduce(
        (suma, item) => suma + item.precio * item.cantidad,
        0,
      ),
    };
    setPedidos((lista) => [pedido, ...lista]);
    setCarrito([]);
    navegar(rol === "cliente" ? "PedidoRealizado" : "DetallePedido", pedido);
    aviso(
      "Pedido creado únicamente con datos de prueba; no se ha registrado ni cobrado en el backend.",
    );
  }

  //aqui van los casos de uso
  async function accion(nombre, datos) {
    if (onAccion) {
      try {
        await onAccion(nombre, datos);
      } catch {
        aviso("No se pudo completar la operación");
      }
      return;
    }

    switch (nombre) {
      case "iniciar-sesion":
        setUsuario({ ...usuario, registro: datos.registro });
        navegar("Principal");
        break;

      case "registrar":
        try{
          await registrarCliente(datos);
          navegar("Principal");
          aviso("Cuenta creada!")
        }catch(error){
          aviso(error.mensaje);
        }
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
        aviso(
          `Reembolso ${estado} en la demostración; no se ha movido dinero.`,
        );
        break;
      }

      case "revocar-sesion":
        setUsuarios((lista) =>
          lista.map((x) => (x.id === datos.id ? { ...x, sesion: null } : x)),
        );
        break;

      case "suspender-usuario":
        setUsuarios((lista) =>
          lista.map((x) =>
            x.id === datos.id ? { ...x, activo: !x.activo } : x,
          ),
        );
        break;

      case "anadir-carrito":
      case "añadir-pedido-fisico":
        const setDestino =
          nombre === "anadir-carrito"
            ? setCarritoCliente
            : setCarritoTrabajador;
        setDestino((lista) => {
          const anterior = lista.find((item) => item.id === datos.id);
          if (anterior)
            return lista.map((item) =>
              item.id === datos.id
                ? { ...item, cantidad: Math.min(item.stock, item.cantidad + 1) }
                : item,
            );
          return datos.stock > 0
            ? [...lista, { ...datos, cantidad: 1 }]
            : lista;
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

  //Configuracion de pantallas:
  //Arreglo de acceso
  const acceso = ["Bienvenida", "Acceso", "IniciarSesion", "Registro"].includes(
    pagina,
  );
  //asignacion de vistas segun rol
  const vistas = rol === "cliente" ? vistasCliente : {
          ...vistasCliente,
          ...vistasTrabajador,
          ...(rol === "administrador" ? vistasAdministrador : {}),
        };

  //Vista es la etiqueta que se usa y se asgina segun la pagina
  //React toma el nombre de la vista
  const Vista = vistas[pagina];
  const props = {
    rol,
    navegar,
    accion,
    seleccion,
    productos,
    categorias,
    pedidos,
    reembolsos,
    usuario,
    usuarios,
    movimientos,
    informes,
    busqueda,
    items,
    cambiarCantidad,
    quitar,
    confirmar: confirmarPedido,
  };

  return (
    <>
      {acceso ? (
        <Vista {...props} />
      ) : (
        <>
          <TopBar
            rol={rol}
            navegar={navegar}
            buscar={(texto) => {
              navegar(
                "Categoria",
                categorias[0] || { id: 0, nombre: "Catálogo" },
              );
              setBusqueda(texto.trim());
            }}
          />

          <div className="estructura">
            <SideBar
              abierta={abierta}
              alternar={() => setAbierta(!abierta)}
              categorias={categorias}
              navegar={navegar}
              sesion={pagina === "MiSesion"}
            />

            <main className="contenido">
              {/*Se carga la vista segun el nombre de Vista, si es registro, muestra registro*/}
              <Vista key={pagina + String(seleccion?.id || "")} {...props} />
            </main>
          </div>
        </>
      )}
      {mensaje && (
        <div className="aviso" role="status">
          {mensaje}
          <button aria-label="Cerrar aviso" onClick={() => setMensaje("")}>
            ×
          </button>
        </div>
      )}
    </>
  );
}
