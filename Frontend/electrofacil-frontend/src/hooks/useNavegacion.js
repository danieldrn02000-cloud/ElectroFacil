import { useRef, useState } from "react";

// Navegación interna con historial, conservando el sistema de vistas y switch.
export function useNavegacion(inicial = "Acceso") {
  const [pagina, setPagina] = useState(inicial);
  const [seleccion, setSeleccion] = useState(null);
  const [abierta, setAbierta] = useState(true);
  const [busqueda, setBusqueda] = useState("");
  const [mensaje, setMensaje] = useState("");
  const historial = useRef([]);

  function mostrar(destino, dato) {
    setMensaje("");
    setBusqueda("");
    setSeleccion(dato);
    setPagina(destino);
    setAbierta(destino !== "Categoria");
  }

  function navegar(destino, dato = null, reemplazar = false) {
    const paginaDestino = destino === "carrito" ? "Carrito" : destino;
    if (reemplazar) historial.current = [];
    else if (paginaDestino !== pagina) historial.current.push({ pagina, seleccion });
    mostrar(paginaDestino, dato);
  }

  function volver() {
    const anterior = historial.current.pop();
    mostrar(anterior?.pagina ?? (pagina === "Acceso" ? "Bienvenida" : "Acceso"), anterior?.seleccion ?? null);
  }

  return {
    pagina, seleccion, setSeleccion, abierta, setAbierta,
    busqueda, setBusqueda, mensaje, setMensaje, navegar, volver,
  };
}
