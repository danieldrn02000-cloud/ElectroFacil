import { useCallback, useEffect, useState } from "react";
import { crearDireccion, leerRuta } from "../app/rutas.js";

// Navegación interna con historial, conservando el sistema de vistas y switch.
export function useNavegacion(inicial = "Acceso") {
  const [ruta, setRuta] = useState(() => leerRuta(inicial)); //lee la direccion actual
  const [abierta, setAbierta] = useState(true);   //abierta controla la barra lateral
  const [mensaje, setMensaje] = useState("");

  // Historial nativo: Atrás y Adelante del navegador actualizan la vista de React.
  useEffect(() => {
    if (window.location.pathname === "/") {
      window.history.replaceState(window.history.state, "", `/${inicial}${window.location.search}`);
    }
    function alCambiarHistorial() {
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

  const navegar = useCallback((destino, dato = null, reemplazar = false) => {
    const { pagina, url } = crearDireccion(destino, dato);
    // Solo datos visuales en history.state: nunca cookies, contraseñas ni roles.
    const estado = { ...window.history.state, electrofacil: { pagina, seleccion: dato } };
    if (reemplazar || window.location.pathname + window.location.search === url) {
      window.history.replaceState(estado, "", url);
    } else {
      window.history.pushState(estado, "", url);
    }
    setRuta(leerRuta(inicial));
    setMensaje("");
    setAbierta(pagina !== "Categoria");
  }, [inicial]);

  // Las actualizaciones del detalle y la búsqueda conservan su entrada de historial.
  function setSeleccion(dato) {
    const actual = leerRuta(inicial);
    const { url } = crearDireccion(actual.pagina, dato, actual.busqueda);
    window.history.replaceState({ ...window.history.state, electrofacil: { pagina: actual.pagina, seleccion: dato } }, "", url);
    setRuta(leerRuta(inicial));
  }

  function setBusqueda(texto) {
    const url = new URL(window.location.href);
    if (texto) url.searchParams.set("buscar", texto);
    else url.searchParams.delete("buscar");
    window.history.replaceState(window.history.state, "", url.pathname + url.search);
    setRuta(leerRuta(inicial));
  }

  // El botón de la interfaz usa el mismo historial que Atrás del navegador.
  const volver = useCallback(() => {
    if (window.history.length > 1) window.history.back();
    else navegar(leerRuta(inicial).pagina === "Acceso" ? "Bienvenida" : "Acceso", null, true);
  }, [inicial, navegar]);

  return {
    ...ruta, setSeleccion, abierta, setAbierta,
    setBusqueda, mensaje, setMensaje, navegar, volver,
  };
}
