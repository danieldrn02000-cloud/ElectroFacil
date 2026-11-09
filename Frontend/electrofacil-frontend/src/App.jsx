import { useCallback, useRef } from "react";
import { useAvisosPedidos } from "./hooks/useAvisosPedidos.js";
import Boton from "./componentes/Boton.jsx";
import SideBar from "./componentes/barras/SideBar.jsx";
import TopBar from "./componentes/barras/TopBar.jsx";
import PaginaNoDisponible from "./componentes/PaginaNoDisponible.jsx";
import EstadoCategorias from "./componentes/EstadoCategorias.jsx";

import { useNavegacion } from "./hooks/useNavegacion.js";
import { useAccion } from "./hooks/useAccion.js";
import { useCategorias } from "./hooks/useCategorias.js";
import { useDatosPagina } from "./hooks/useDatosPagina.js";
import EstadoDatos from "./componentes/EstadoDatos.jsx";
import { useSesionAutenticada } from "./hooks/useSesionAutenticada.js";
import { esPaginaPublica, requiereSeleccion, resolverSeleccion } from "./app/rutas.js";
import{
  vistasCliente, vistasTrabajador, vistasAdministrador
} from "./app/vistas.js";

export default function App({ onAccion }) {
  const secuenciaAviso = useRef(0);

  // Navegación y estado visual; la sesión real determina el rol tras autenticar.
  const {
    pagina: paginaRuta, idSeleccion, ruta, abierta, setAbierta,
    busqueda, setBusqueda, mensaje, setMensaje, navegar: navegarRuta, volver,
  } = useNavegacion("Bienvenida");
  const {
    sesion, setSesion, usuario, setUsuario,
    invalidarSesion,
  } = useSesionAutenticada(ruta, navegarRuta);
  const rol = sesion?.rol ?? "cliente";
  const avisosPedidos = useAvisosPedidos(sesion);
  const { abrir: abrirAvisosPedidos } = avisosPedidos;
  const navegar = useCallback((destino, ...args) => {
    if (destino === (rol === "cliente" ? "MisPedidos" : "Pedidos")) abrirAvisosPedidos().catch(() => setMensaje("No se pudo confirmar la lectura de avisos. Intenta abrir Pedidos otra vez."));
    navegarRuta(destino, ...args);
  }, [navegarRuta, abrirAvisosPedidos, setMensaje, rol]);

  // Mostrar contenido público mientras se recupera la identidad, sin bloquear la aplicación.
  const pagina = !sesion && !esPaginaPublica(paginaRuta) ? "Bienvenida" : paginaRuta;

  // Categorías y lecturas de la pantalla, con responsabilidades de transporte y presentación separadas.
  const estadoCategorias = useCategorias(sesion);
  const { categorias, cargandoCategorias, errorCategorias } = estadoCategorias;
  const datosPagina = useDatosPagina(sesion, pagina, avisosPedidos.revision, ruta);
  const { productos, pedidos, reembolsos, usuarios, movimientos, items, pagos, eventosPago, notificaciones, informes, sesiones, carrito, carritoRevision } = datosPagina;
  const seleccion = resolverSeleccion({ pagina, idSeleccion }, { categorias, productos, pedidos, reembolsos, usuarios, notificaciones });
  // La ruta y los datos actuales determinan el resaltado, también al recargar o volver atrás.
  const categoriaSeleccionada = ["Categoria", "AnadirCategoria"].includes(pagina)
    ? idSeleccion
    : ["Producto", "AnadirProducto"].includes(pagina) ? seleccion?.categoria_id : null;

  // El usuario autenticado procede del backend.
  // Su estado y restauración están encapsulados en useSesionAutenticada.
  const aviso = (texto, tono) => setMensaje({ texto, tono, id: ++secuenciaAviso.current });

  // Conecta explícitamente las dependencias del coordinador de acciones.
  const accion = useAccion({
    onAccion, setSesion, setUsuario,
    navegar, aviso, rol, actualizarCarrito: datosPagina.actualizarCarrito,
    actualizarPedidos: datosPagina.actualizarPedidos,
    actualizarCatalogo: () => {
      estadoCategorias.reintentarCategorias();
      datosPagina.reintentarDatos();
    },
  });

  // Mantener callbacks de presentación sin simular escrituras ni pedidos locales.
  const cambiarCantidad = (id, delta) => accion("cambiar-cantidad", { id, delta });
  const quitar = (id) => accion("quitar-carrito", { id });
  const confirmarPedido = (datos) => accion("confirmar-pedido", datos);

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
  const requiereObjeto = requiereSeleccion(pagina) || (["AnadirCategoria", "AnadirProducto"].includes(pagina) && idSeleccion !== null);
  const Vista = (requiereObjeto && !seleccion ? null : vistas[pagina]) ?? PaginaNoDisponible;
  const props = { nuevosPedidos: avisosPedidos.nuevo, rol, navegar, volver, invalidarSesion, accion, seleccion, productos, ...estadoCategorias,
    flujo: ruta.flujo,
    accionUsuario: ruta.accionUsuario,
    pedidos, reembolsos, usuario, usuarios, movimientos, informes, busqueda, items, pagos, eventosPago, notificaciones, sesiones,
    carrito, carritoRevision, cambiarCantidad, quitar, confirmar: confirmarPedido,
  };

  // La validación inicial y los 401 se coordinan en el hook sin una pantalla de espera.

  return (
    <>
      {acceso ? (
        <Vista {...props} />
      ) : (
        <>
          <TopBar
            rol={rol}
            pedidoListo={rol === "cliente" && avisosPedidos.nuevo}
            buscando={pagina === "Productos" && datosPagina.cargandoDatos}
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
              categoriaSeleccionada={categoriaSeleccionada}
              abierta={abierta}
              alternar={() => setAbierta(!abierta)}
              {...estadoCategorias}
              navegar={navegar}
              sesion={["MiSesion", "AnadirSugerencia"].includes(pagina)}
            />

            <main className="contenido">
              {datosPagina.errorActualizacion && <div className="actualizacion-pedido-error">
                <p role="alert" className="error-formulario">No se pudieron actualizar los datos del pedido. Se conserva la última lectura disponible.</p>
                <Boton onClick={datosPagina.actualizarPedidos}>Reintentar actualización</Boton>
              </div>}
              {/*Muestra el componente de la pagina seleccionado, le entrega sus propiedades y controla cuando react debe reiniciarlo
              key controla la identidad del componente para react, por ejemplo producto 8 */}
              {datosPagina.cargandoDatos || datosPagina.errorDatos ? (
                <EstadoDatos {...datosPagina} pagina={pagina} />
              ) : ["Principal", "Categoria", "AnadirCategoria", "AnadirProducto", "Inventario", "NuevoAbastecimiento"].includes(pagina) && (cargandoCategorias || errorCategorias) ? (
                <EstadoCategorias {...estadoCategorias} pagina={pagina} />
              ) : (
                <Vista key={pagina + String(seleccion?.id || "")} {...props} />
              )}
            </main>
          </div>
        </>
      )}
  
      {avisosPedidos.mensaje && <div key={`pedidos-${avisosPedidos.avisoId}`} className="aviso-pedidos" role="status"><span>{avisosPedidos.mensaje}</span><Boton aria-label="Cerrar aviso de pedidos" onClick={avisosPedidos.cerrar}>X</Boton></div>}
      {mensaje && (
        <div key={typeof mensaje === "object" ? mensaje.id : mensaje} className={`aviso ${typeof mensaje === "object" && mensaje.tono ? `aviso-${mensaje.tono}` : ""}`} role="status">
          {typeof mensaje === "object" ? mensaje.texto : mensaje}
          <Boton aria-label="Cerrar aviso" onClick={() => setMensaje("")}>
            ×
          </Boton>
        </div>
      )}
    </>
  );
}
