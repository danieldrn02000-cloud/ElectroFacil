import { useCallback, useEffect, useRef, useState } from "react";
import { obtenerAvisosPedidos, reconocerAvisosPedidos } from "../services/pedidos.js";
import { urlSocketPedidos } from "../services/clienteHttp.js";

// Un socket por identidad; el cursor persistente recupera pedidos recibidos durante la ausencia.
export function useAvisosPedidos(sesion) {
  const [estado, setEstado] = useState({
    identidad: null,
    nuevo: false,
    mensaje: "",
    revision: 0,
  });
  const ultimo = useRef(0);

  //verifica identidad
  const identidad =
    sesion && sesion.rol !== "cliente"
      ? (sesion.usuario_registro ?? sesion.registro)
      : null;

  useEffect(() => {
    if (!identidad) return;
    let cerrado = false,
      socket,
      temporizador,
      espera = 1000;
    ultimo.current = 0;

    function recibir(dato) {
      if (cerrado || dato.tipo === "latido") return;
      const id = dato.hasta_evento;
    
      if (id < ultimo.current) return;
      const esNuevo = id > ultimo.current;
      ultimo.current = id;
    
      setEstado((anterior) => ({
        identidad,
        nuevo: dato.hay_nuevos,
        mensaje:
          dato.hay_nuevos && esNuevo
            ? dato.tipo === "nuevo"
              ? "HAY UN NUEVO PEDIDO"
              : "HAY NUEVOS PEDIDOS"
            : anterior.identidad === identidad
              ? anterior.mensaje
              : "",
        revision: anterior.revision + (esNuevo ? 1 : 0),
      }));
    }
    
    obtenerAvisosPedidos()
      .then((dato) => recibir({ ...dato, tipo: "resumen" }))
      .catch(() => {});
    
      function conectar() {
      if (cerrado) return;
      socket = new WebSocket(urlSocketPedidos());
      socket.onopen = () => {
        espera = 1000;
      };
      socket.onmessage = (evento) => {
        try {
          recibir(JSON.parse(evento.data));
        } catch {
          /* Descartar mensajes no JSON. */
        }
      };
      socket.onclose = (evento) => {
        if (!cerrado && evento.code !== 1008) {
          temporizador = setTimeout(conectar, espera);
          espera = Math.min(espera * 2, 30000);
        }
      };
    }
    conectar();
    return () => {
      cerrado = true;
      clearTimeout(temporizador);
      socket?.close();
    };
  }, [identidad]);
  
  const abrir = useCallback(async () => {
    const hasta = ultimo.current;
    const resultado = await reconocerAvisosPedidos(hasta);
    setEstado((anterior) =>
      anterior.identidad === identidad
        ? {
            ...anterior,
            nuevo: resultado.hay_nuevos || ultimo.current > hasta,
            mensaje:
              resultado.hay_nuevos || ultimo.current > hasta
                ? anterior.mensaje
                : "",
          }
        : anterior,
    );
  }, [identidad]);
  
  return {
    nuevo: estado.identidad === identidad && estado.nuevo,
    mensaje: estado.identidad === identidad ? estado.mensaje : "",
    revision: estado.revision,
    abrir,
    cerrar: () => setEstado((anterior) => ({ ...anterior, mensaje: "" })),
  };
}
