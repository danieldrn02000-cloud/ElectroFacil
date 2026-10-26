import SideBar from "./componentes/barras/SideBar.jsx";
import TopBar from "./componentes/barras/TopBar.jsx";
import PaginaNoDisponible from "./componentes/PaginaNoDisponible.jsx";
import EstadoCategorias from "./componentes/EstadoCategorias.jsx";

import { useNavegacion } from "./hooks/useNavegacion.js";
import { useAccion } from "./hooks/useAccion.js";
import { useCategorias } from "./hooks/useCategorias.js";
import { MODULOS_PENDIENTES } from "./app/modulosPendientes.js";
import { useSesionAutenticada } from "./hooks/useSesionAutenticada.js";
import { esPaginaPublica, requiereSeleccion, resolverSeleccion } from "./app/rutas.js";
import{
  vistasCliente, vistasTrabajador, vistasAdministrador
} from "./app/vistas.js";

export default function App({ onAccion, informes = [] }) {
  //const parametro = new URLSearchParams(window.location.search).get("rol");
  // La URL selecciona pantallas, pero únicamente el backend determina el rol.

  // Navegación y estado visual; la sesión real determina el rol tras autenticar.
  const {
    pagina, idSeleccion, abierta, setAbierta,
    busqueda, setBusqueda, mensaje, setMensaje, navegar, volver,
  } = useNavegacion("Bienvenida");
  const {
    sesion, setSesion, usuario, setUsuario,
    restaurando, errorRestauracion, redirigiendo, invalidarSesion,
  } = useSesionAutenticada(pagina, navegar);
  const rol = sesion?.rol ?? "cliente";

  // Categorías del backend; los demás módulos conservan sus contratos de lectura vacíos.
  const estadoCategorias = useCategorias(sesion);
  const { categorias, cargandoCategorias, errorCategorias } = estadoCategorias;
  const { productos, pedidos, reembolsos, usuarios, movimientos, items } = MODULOS_PENDIENTES;
  const seleccion = resolverSeleccion({ pagina, idSeleccion }, { categorias });

  // El usuario autenticado procede del backend.
  // Su estado y restauración están encapsulados en useSesionAutenticada.

  const aviso = (texto) => setMensaje(texto);

  // Conecta explícitamente las dependencias del coordinador de acciones.
  const accion = useAccion({
    onAccion, setSesion, setUsuario,
    navegar, aviso,
  });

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
  const acceso = esPaginaPublica(pagina);
  //asignacion de vistas segun rol
  const vistas = rol === "cliente" ? vistasCliente : {
          ...vistasCliente,
          ...vistasTrabajador,
          ...(rol === "administrador" ? vistasAdministrador : {}),
        };

  //Vista es la etiqueta que se usa y se asgina segun la pagina
  //React toma el nombre de la vista
  const Vista = (requiereSeleccion(pagina) && !seleccion ? null : vistas[pagina]) ?? PaginaNoDisponible;
  const props = {
    rol,
    navegar,
    volver,
    invalidarSesion,
    accion,
    seleccion,
    productos,
    ...estadoCategorias,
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

  // Conservar la dirección mientras se valida la cookie; no mostrar datos privados antes.
  if (restaurando || redirigiendo) return <p role="status">Comprobando tu sesión...</p>;
  if (errorRestauracion) return <p role="alert">No se pudo comprobar tu sesión. Revisa la conexión y recarga esta página.</p>;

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
                "Productos",
              );
              setBusqueda(texto.trim());
            }}
          />

          <div className="estructura">
            <SideBar
              abierta={abierta}
              alternar={() => setAbierta(!abierta)}
              {...estadoCategorias}
              navegar={navegar}
              sesion={pagina === "MiSesion"}
            />

            <main className="contenido">
              {/*Muestra el componente de la pagina seleccionado, le entrega sus propiedades y controla cuando react debe reiniciarlo
              key controla la identidad del componente para react, por ejemplo producto 8
              */}
              {["Principal", "Categoria", "AnadirCategoria"].includes(pagina) && (cargandoCategorias || errorCategorias) ? (
                <EstadoCategorias {...estadoCategorias} />
              ) : (
                <Vista key={pagina + String(seleccion?.id || "")} {...props} />
              )}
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
