import { useCallback, useEffect, useState } from "react";
import { crearDireccion, leerRuta } from "../app/rutas.js";

// Navegación interna con historial, conservando el sistema de vistas y switch.
export function useNavegacion(inicial = "Acceso") {
  //lee la direccion actual, si se recarga en mis Pedidos, puede volver a identifica esa pantalla
  const [ruta, setRuta] = useState(() => leerRuta(inicial)); 
  //controla estado visual
  const [abierta, setAbierta] = useState(true);   //abierta controla la barra lateral
  const [mensaje, setMensaje] = useState("");

  // Historial nativo: Atrás y Adelante del navegador actualizan la vista de React.
  useEffect(() => {
    //reemplaza la entrada actual al autenticar, redirigir o cambiar datos de la seleccion, evitando duplicar una misma direccion
    if (window.location.pathname === "/") {
      window.history.replaceState(window.history.state, "", `/${inicial}${window.location.search}`);
    }
    function alCambiarHistorial() {
      //volver a leer la URL, actualiza 
      const actual = leerRuta(inicial);
      setRuta(actual);
      setMensaje("");
      setAbierta(actual.pagina !== "Categoria");
    }
    //escuchar atras y adelante, se activa cuando se activa otra entrada del historial
    window.addEventListener("popstate", alCambiarHistorial);
    //la limpieza del efecto limpia el listener
    return () => window.removeEventListener("popstate", alCambiarHistorial);
  }, [inicial]);

  //construye la direccion y prepara el estado visual asociado
  const navegar = useCallback((destino, dato = null, reemplazar = false) => {
    const { pagina, url } = crearDireccion(destino, dato);

    // El historial identifica la página; sus registros se recuperan desde la API.
    const estado = { ...window.history.state, electrofacil: { pagina } };

    if (reemplazar || window.location.pathname + window.location.search === url) {
      window.history.replaceState(estado, "", url); //modifica la entrada actual
    } else {
      window.history.pushState(estado, "", url);   //añade nueva entrada
    }
    setRuta(leerRuta(inicial)); //configura ruta
    setMensaje("");
    setAbierta(pagina !== "Categoria");
  }, [inicial]);

  // Las actualizaciones de búsqueda conservan su entrada de historial.
  function setBusqueda(texto) {
    const url = new URL(window.location.href); //consigue url

    if (texto) url.searchParams.set("buscar", texto);   //si hay texto añade buscar y el texto
    else url.searchParams.delete("buscar");  //si no lo elimina
    window.history.replaceState(window.history.state, "", url.pathname + url.search);
    setRuta(leerRuta(inicial));  //configura la ruta
  }

  // El botón de la interfaz usa el mismo historial que Atrás del navegador.
  const volver = useCallback(() => {
    //si hay entrada anterior regresa
    if (window.history.length > 1) window.history.back(); 
    //si no utiliza una pantalla de respaldo
    else navegar(leerRuta(inicial).pagina === "Acceso" ? "Bienvenida" : "Acceso", null, true);
  }, [inicial, navegar]);

  return {
    ...ruta, ruta, abierta, setAbierta,
    setBusqueda, mensaje, setMensaje, navegar, volver,
  };
}
