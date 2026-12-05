import { useCallback, useEffect, useRef, useState } from "react";
import { useAvisosPedidos } from "./hooks/useAvisosPedidos.js";
import { useAvisosReembolsos } from './hooks/useAvisosReembolsos.js'; //avisos de reembolso
import { useColaAvisos } from "./hooks/useColaAvisos.js";
import Boton from "./componentes/Boton.jsx";
import SideBar, { MenuCategoriasMovil } from "./componentes/barras/SideBar.jsx";
import TopBar from "./componentes/barras/TopBar.jsx";
import PaginaNoDisponible from "./componentes/PaginaNoDisponible.jsx";
import EstadoCategorias from "./componentes/EstadoCategorias.jsx";

import { useNavegacion } from "./hooks/useNavegacion.js";
import { useAccion } from "./hooks/useAccion.js";
import { useCategorias } from "./hooks/useCategorias.js";
import { useDatosPagina } from "./hooks/useDatosPagina.js";
import EstadoDatos from "./componentes/EstadoDatos.jsx";
import { useSesionAutenticada } from "./hooks/useSesionAutenticada.js";
import {
  esPaginaPublica,
  requiereSeleccion,
  resolverSeleccion,
} from "./app/rutas.js";
import {
  vistasCliente,
  vistasTrabajador,
  vistasAdministrador,
} from "./app/vistas.js";

export default function App({ onAccion }) {
  const secuenciaAviso = useRef(0);
  const [sidebarAbierta, setSidebarAbierta] = useState(true);
  const [menuMovilAbierto, setMenuMovilAbierto] = useState(false);

  // Navegación y estado visual; la sesión real determina el rol tras autenticar.
  const {
    pagina: paginaRuta,
    idSeleccion,
    categoriaInicialId,
    ruta,
    busqueda,
    setBusqueda,
    mensaje,
    setMensaje,
    navegar: navegarRuta,
    volver,
  } = useNavegacion("Bienvenida");
  const { sesion, setSesion, usuario, setUsuario, invalidarSesion } =
    useSesionAutenticada(ruta, navegarRuta);
  const rol = sesion?.rol ?? "cliente";
  const identidadAvisos = sesion
    ? `${rol}:${sesion.usuario_registro ?? sesion.registro}`
    : "publico";
  const colaAvisos = useColaAvisos(identidadAvisos);

  const { agregar: agregarAviso, retirarGrupo } = colaAvisos;
  const avisosPedidos = useAvisosPedidos(sesion, agregarAviso, retirarGrupo);
  const avisosReembolsos = useAvisosReembolsos(sesion, agregarAviso, retirarGrupo); //avisos de reembolso
  const { abrir: abrirAvisosPedidos } = avisosPedidos;
  const { abrir: abrirAvisosReembolsos } = avisosReembolsos; //avisos reembolso
  const navegar = useCallback(
    (destino, ...args) => {
      if (destino === (rol === "cliente" ? "MisPedidos" : "Pedidos"))
        abrirAvisosPedidos().catch(() =>
          setMensaje({
            texto:
              "No se pudo confirmar la lectura de avisos. Intenta abrir Pedidos otra vez.",
            id: ++secuenciaAviso.current,
          }),
        );
      
        if (destino === 'Reembolsos' && rol !== 'cliente') {
        abrirAvisosReembolsos().catch(() => setMensaje({
          texto: 'No se pudo confirmar la lectura de avisos de reembolso.',
          id: ++secuenciaAviso.current,
        }));
      }
      navegarRuta(destino, ...args);
    },
    [navegarRuta, abrirAvisosPedidos, abrirAvisosReembolsos, setMensaje, rol],
  );

  // Mostrar contenido público mientras se recupera la identidad, sin bloquear la aplicación.
  const pagina =
    !sesion && !esPaginaPublica(paginaRuta) ? "Bienvenida" : paginaRuta;

  // Categorías y lecturas de la pantalla, con responsabilidades de transporte y presentación separadas.
  const estadoCategorias = useCategorias(sesion);
  const { categorias, cargandoCategorias, errorCategorias } = estadoCategorias;
  const datosPagina = useDatosPagina(
    sesion,
    pagina,
    avisosPedidos.revision,
    ruta,
    avisosReembolsos.revision,
    avisosPedidos.revisionStock,
  );
  const {
    categoriasSinGarantia,
    productos,
    pedidos,
    reembolsos,
    usuarios,
    movimientos,
    items,
    pagos,
    eventosPago,
    notificaciones,
    informes,
    sesiones,
    carrito,
    carritoRevision,
    carritoPagoEnLinea,
  } = datosPagina;
  const seleccion = resolverSeleccion(
    { pagina, idSeleccion },
    {
      categorias,
      productos,
      pedidos,
      reembolsos,
      usuarios,
      notificaciones,
      movimientos,
    },
  );

  // La ruta y los datos actuales determinan el resaltado, también al recargar o volver atrás.
  const categoriaSeleccionada = ["Categoria", "AnadirCategoria"].includes(
    pagina,
  )
    ? idSeleccion
    : ["Producto", "AnadirProducto"].includes(pagina)
      ? seleccion?.categoria_id
      : null;

  // El usuario autenticado procede del backend.
  // Su estado y restauración están encapsulados en useSesionAutenticada.
  const aviso = (texto, tono) =>
    setMensaje({ texto, tono, id: ++secuenciaAviso.current });
  useEffect(() => {
    if (!mensaje) return;
    agregarAviso({
      id: `general:${typeof mensaje === "object" ? mensaje.id : mensaje}`,
      texto: typeof mensaje === "object" ? mensaje.texto : mensaje,
      tono: mensaje.tono,
      clase: "aviso",
    });
    setMensaje("");
  }, [mensaje, agregarAviso, setMensaje]);

  // Conecta explícitamente las dependencias del coordinador de acciones.
  const accion = useAccion({
    onAccion,
    setSesion,
    setUsuario,
    navegar,
    aviso,
    rol,
    actualizarCarrito: datosPagina.actualizarCarrito,
    actualizarPedidos: datosPagina.actualizarPedidos,
    actualizarDatos: datosPagina.actualizarDatos,
    actualizarCatalogo: () => {
      estadoCategorias.reintentarCategorias();
      datosPagina.reintentarDatos();
    },
  });

  // Mantener callbacks de presentación sin simular escrituras ni pedidos locales.
  const cambiarCantidad = (id, delta) =>
    accion("cambiar-cantidad", { id, delta });
  const quitar = (id) => accion("quitar-carrito", { id });
  const confirmarPedido = (datos) => accion("confirmar-pedido", datos);

  //Configuracion de pantallas:
  //Arreglo de acceso
  const acceso = esPaginaPublica(pagina);
  //asignacion de vistas segun rol
  const vistas =
    rol === "cliente"
      ? vistasCliente
      : {
          ...vistasCliente,
          ...vistasTrabajador,
          ...(rol === "administrador" ? vistasAdministrador : {}),
        };

  //Vista es la etiqueta que se usa y se asgina segun la pagina
  //React toma el nombre de la vista
  const requiereObjeto =
    requiereSeleccion(pagina) ||
    (["AnadirCategoria", "AnadirProducto"].includes(pagina) &&
      idSeleccion !== null);
  const Vista =
    (requiereObjeto && !seleccion ? null : vistas[pagina]) ??
    PaginaNoDisponible;

  const props = {
    idSeleccion,
    categoriaInicialId,
    nuevosPedidos: avisosPedidos.nuevo,
    rol,
    navegar,
    volver,
    invalidarSesion,
    accion,
    seleccion,
    productos,
    ...estadoCategorias,
    flujo: ruta.flujo,
    accionUsuario: ruta.accionUsuario,
    categoriasSinGarantia,
    pedidos,
    reembolsos,
    usuario,
    usuarios,
    movimientos,
    informes,
    busqueda,
    items,
    pagos,
    eventosPago,
    notificaciones,
    sesiones,
    carrito,
    carritoRevision,
    carritoPagoEnLinea,
    cambiarCantidad,
    quitar,
    confirmar: confirmarPedido,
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
            menuMovilAbierto={menuMovilAbierto}
            abrirMenuMovil={() => setMenuMovilAbierto(true)}
            buscando={pagina === "Productos" && datosPagina.cargandoDatos}
            navegar={navegar}
            buscar={(texto) => {
              navegar("Productos");
              setBusqueda(texto.trim());
            }}
          />
          <MenuCategoriasMovil
            abierto={menuMovilAbierto}
            cerrar={() => setMenuMovilAbierto(false)}
            rol={rol}
            pedidoListo={rol === "cliente" && avisosPedidos.nuevo}
            {...estadoCategorias}
            categoriaSeleccionada={categoriaSeleccionada}
            navegar={navegar}
          />

          <div className="estructura">
            <SideBar
              categoriaSeleccionada={categoriaSeleccionada}
              abierta={sidebarAbierta}
              alternar={() => setSidebarAbierta((abierta) => !abierta)}
              {...estadoCategorias}
              navegar={navegar}
              sesion={["MiSesion", "AnadirSugerencia"].includes(pagina)}
            />

            <main className="contenido">
              {datosPagina.errorActualizacion && (
                <div className="actualizacion-pedido-error">
                  <p role="alert" className="error-formulario">
                    No se pudieron actualizar los datos. Se conserva la última
                    lectura disponible.
                  </p>
                  <Boton onClick={datosPagina.actualizarPedidos}>
                    Reintentar actualización
                  </Boton>
                </div>
              )}
              {/*Muestra el componente de la pagina seleccionado, le entrega sus propiedades y controla cuando react debe reiniciarlo
              key controla la identidad del componente para react, por ejemplo producto 8 */}
              {datosPagina.cargandoDatos || datosPagina.errorDatos ? (
                <EstadoDatos {...datosPagina} pagina={pagina} />
              ) : [
                  "Principal",
                  "Categoria",
                  "AnadirCategoria",
                  "AnadirProducto",
                  "Inventario",
                  "NuevoAbastecimiento",
                ].includes(pagina) &&
                (cargandoCategorias || errorCategorias) ? (
                <EstadoCategorias {...estadoCategorias} pagina={pagina} />
              ) : (
                <Vista key={`${pagina}:${seleccion?.id ?? ""}:${categoriaInicialId ?? ""}`} {...props} />
              )}
            </main>
          </div>
        </>
      )}

      {colaAvisos.actual && (
        <div
          key={colaAvisos.actual.id}
          className={`${colaAvisos.actual.clase} ${colaAvisos.actual.tono ? `aviso-${colaAvisos.actual.tono}` : ""}`}
          role="status"
        >
          <span>{colaAvisos.actual.texto}</span>
          <Boton
            aria-label={
              colaAvisos.actual.grupo === 'reembolsos'
                ? 'Cerrar aviso de reembolsos'
                : colaAvisos.actual.clase === "aviso-pedidos"
                  ? "Cerrar aviso de pedidos"
                  : "Cerrar aviso"
            }
            onClick={colaAvisos.cerrar}
          >
            ×
          </Boton>
        </div>
      )}
    </>
  );
}
