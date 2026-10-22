import { useState } from "react";
import SideBar from "./componentes/barras/SideBar.jsx";
import TopBar from "./componentes/barras/TopBar.jsx";

import { useNavegacion } from "./hooks/useNavegacion.js";
import {accion} from "./hooks/useAccion.js";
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
  const rolAcceso = ["trabajador", "administrador"].includes(parametro) ? parametro : "cliente";
  const [sesion, setSesion] = useState(null);
  const rol = sesion?.rol ?? rolAcceso;

  // Navegación y estado visual; la sesión real determina el rol tras autenticar.
  const {
    pagina, seleccion, setSeleccion, abierta, setAbierta,
    busqueda, setBusqueda, mensaje, setMensaje, navegar, volver,
  } = useNavegacion("Bienvenida");

  // Datos de los módulos todavía pendientes de conexión.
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
    volver,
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
              {/*Muestra el componente de la pagina seleccionado, le entrega sus propiedades y controla cuando react debe reiniciarlo
              key controla la identidad del componente para react, por ejemplo producto 8
              */}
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
