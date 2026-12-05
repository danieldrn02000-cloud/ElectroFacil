import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { CARGADORES, CONSULTAS_PAGINA } from "../app/consultasPagina.js";
import { adaptarDatos } from "../adaptadores/datosInterfaz.js";

const PAGINAS_CON_STOCK = new Set(["Productos", "Categoria", "Producto", "Carrito", "NuevoAbastecimiento"]);

export function useDatosPagina(sesion, pagina, revisionExterna = 0, ruta = null, revisionReembolsos = 0, revisionStock = 0) {
  // La identidad y los recursos identifican la respuesta; no reutilizar datos de otro usuario.
  const [resultado, setResultado] = useState(null);
  const [revision, setRevision] = useState(0);
  const ultimaConsulta = useRef(null);
  const contextoActual = useRef(null);
  //clave consulta la configuracion, por ejemplo si la pagina es carrito, se consulta carrito e items carrito
  const clave = (CONSULTAS_PAGINA[pagina] ?? []).join(",");

  const rutaCatalogo = ["Producto", "Productos", "Categoria"].includes(pagina) ? ruta : null;
  const revisionPedidos = ["Pedidos", "MisPedidos", "DetallePedido", "FinalizarPedido", "PedidoRealizado", "Reprogramacion", "CambioMetodoPago"].includes(pagina) ? revisionExterna : 0;
  const revisionSolicitudes = ['Reembolsos', 'DetalleReembolso', 'CategoriasSinGarantia'].includes(pagina) ? revisionReembolsos : 0;
  const muestraStock = PAGINAS_CON_STOCK.has(pagina);
  const revisionExistencias = muestraStock ? revisionStock : 0;
  const conservarDetalle = muestraStock || ['Reembolsos', 'CategoriasSinGarantia', "solicitarReembolso", "DetalleReembolso", "solicitudRealizada", "DetallePedido", "FinalizarPedido", "Reprogramacion", "CambioMetodoPago", "DetalleUsuario"].includes(pagina);

  const consultar = useCallback((signal) => {
    if (!sesion || !clave) return null;
    const solicitud = { sesion, clave, pendiente: true };
    ultimaConsulta.current = solicitud;
    const recursos = clave.split(",");

    // Peticiones independientes en paralelo; todas son GET y conservan sus errores.
    solicitud.promesa = Promise.all(
      recursos.map(async (recurso) => [
        recurso,
        await CARGADORES[recurso]({ signal }),
      ]),
    )
      .then((entradas) => {
        if (!signal?.aborted && ultimaConsulta.current === solicitud)
          setResultado({
            sesion,
            clave,
            revision,
            colecciones: Object.fromEntries(entradas),
            error: null,
            errorActualizacion: null,
          });
      })
      .catch((error) => {
        if (signal?.aborted) return;
        if (ultimaConsulta.current === solicitud)
          setResultado((anterior) => conservarDetalle && anterior?.sesion === sesion && anterior.clave === clave && anterior.revision === revision && !anterior.error
            ? { ...anterior, errorActualizacion: error }
            : { sesion, clave, revision, colecciones: {}, error });
        throw error;
      })
      .finally(() => { solicitud.pendiente = false; });
    return solicitud;
  }, [sesion, clave, revision, conservarDetalle]);

  useEffect(() => {
    const contexto = { sesion, clave, revisionExistencias, consultar };
    contextoActual.current = contexto;
    
    if (!sesion || !clave) return () => { contextoActual.current = null; ultimaConsulta.current = null; };
    const controlador = new AbortController();
    
    consultar(controlador.signal).promesa.catch(() => {}); // El error ya queda en el estado de lectura.
    return () => {
      controlador.abort();
      if (contextoActual.current === contexto) { contextoActual.current = null; ultimaConsulta.current = null; }
    };
  }, [sesion, clave, consultar, revisionPedidos, revisionSolicitudes, revisionExistencias, rutaCatalogo]);

  // Refrescar sin invalidar la vista; si llega un evento WebSocket, esperar su lectura más reciente.
  const actualizarPedidos = useCallback(async () => {
    // Una escritura iniciada en otra pantalla no puede sustituir la lectura de la pantalla actual.
    if (contextoActual.current?.sesion !== sesion || contextoActual.current?.clave !== clave) return;
    
    let solicitud = consultar();
    while (solicitud) {
      try { await solicitud.promesa; }
      catch (error) { if (ultimaConsulta.current === solicitud) throw error; }
    
      const siguiente = ultimaConsulta.current;
      if (siguiente === solicitud || siguiente?.sesion !== sesion || siguiente?.clave !== clave) break;
      solicitud = siguiente;
    }
  }, [consultar, sesion, clave]);

  // Normalizar DTO fuera de las páginas; distinguir carga/error de una lista realmente vacía.
  const actual =
    resultado?.sesion === sesion &&
    resultado.clave === clave &&
    resultado.revision === revision
      ? resultado
      : null;

  const proyeccion = useMemo(() => {
    try {
      return { datos: adaptarDatos(actual?.colecciones ?? {}), error: null };
    } catch (error) {
      return { datos: adaptarDatos({}), error };
    }
  }, [actual]);
  
  return {
    ...proyeccion.datos,
    cargandoDatos: Boolean(sesion && clave && !actual),
    errorDatos: actual?.error ?? proyeccion.error,
    errorActualizacion: actual?.errorActualizacion,
    actualizarPedidos,
    actualizarDatos: actualizarPedidos,
    
    reintentarDatos: () => setRevision((valor) => valor + 1),
    actualizarCarrito: (carritoActual) => {
      const contexto = contextoActual.current;
      if (contexto?.sesion !== sesion || contexto.clave !== "carritoActual") return;
      setResultado((anterior) => anterior?.sesion === sesion && anterior.clave === "carritoActual"
        ? { ...anterior, colecciones: { carritoActual } } : anterior);
      // Una lectura que coincidió con una escritura puede contener cantidades o stock anteriores.
      if (ultimaConsulta.current?.pendiente || contexto.revisionExistencias !== revisionExistencias) {
        contexto.consultar().promesa.catch(() => {});
      }
    },
  };
}
