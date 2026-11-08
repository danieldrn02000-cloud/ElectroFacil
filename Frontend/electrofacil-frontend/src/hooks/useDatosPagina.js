import { useEffect, useMemo, useState } from "react";
import { CARGADORES, CONSULTAS_PAGINA } from "../app/consultasPagina.js";
import { adaptarDatos } from "../adaptadores/datosInterfaz.js";

export function useDatosPagina(sesion, pagina, revisionExterna = 0, ruta = null) {
  // La identidad y los recursos identifican la respuesta; no reutilizar datos de otro usuario.
  const [resultado, setResultado] = useState(null);
  const [revision, setRevision] = useState(0);
  //clave consulta la configuracion, por ejemplo si la pagina es carrito, se consulta carrito e items carrito
  const clave = (CONSULTAS_PAGINA[pagina] ?? []).join(",");

  const rutaCatalogo = ["Producto", "Productos", "Categoria"].includes(pagina) ? ruta : null;
  const revisionPedidos = ["Pedidos", "MisPedidos", "DetallePedido", "FinalizarPedido", "PedidoRealizado"].includes(pagina) ? revisionExterna : 0;
  useEffect(() => {
    if (!sesion || !clave) return;
    const controlador = new AbortController();
    const recursos = clave.split(",");

    // Peticiones independientes en paralelo; todas son GET y conservan sus errores.
    Promise.all(
      recursos.map(async (recurso) => [
        recurso,
        await CARGADORES[recurso]({ signal: controlador.signal }),
      ]),
    )
      .then((entradas) => {
        if (!controlador.signal.aborted)
          setResultado({
            sesion,
            clave,
            revision,
            colecciones: Object.fromEntries(entradas),
            error: null,
          });
      })
      .catch((error) => {
        if (!controlador.signal.aborted)
          setResultado({ sesion, clave, revision, colecciones: {}, error });
      });
    return () => controlador.abort();
  }, [sesion, clave, revision, revisionPedidos, rutaCatalogo]);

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
    
    reintentarDatos: () => setRevision((valor) => valor + 1),
    actualizarCarrito: (carritoActual) => setResultado((anterior) =>
      anterior?.sesion === sesion && anterior.clave === "carritoActual"
        ? { ...anterior, colecciones: { carritoActual } } : anterior),
  };
}
