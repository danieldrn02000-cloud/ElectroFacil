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
    avisoId: 0,
  });
  const ultimo = useRef(0);
  //verifica identidad
  const cliente = sesion?.rol === "cliente";
  const identidad = sesion ? `${sesion.rol}:${sesion.usuario_registro ?? sesion.registro}` : null;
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
      setEstado((anterior) => ({ identidad, nuevo: dato.hay_nuevos,
        avisoId: anterior.avisoId + (dato.hay_nuevos && esNuevo ? 1 : 0),
        mensaje: !dato.hay_nuevos ? "" : esNuevo ? (cliente ? "tu pedido ya esta listo!" : dato.tipo === "nuevo" ? "HAY UN NUEVO PEDIDO" : "HAY NUEVOS PEDIDOS") : anterior.identidad === identidad ? anterior.mensaje : "",
        revision: anterior.revision + (esNuevo || dato.refrescar ? 1 : 0) }));
    }
    obtenerAvisosPedidos(cliente).then((dato) => recibir({ ...dato, tipo: "resumen" })).catch(() => {});
    function conectar() {
      if (cerrado) return;
      socket = new WebSocket(urlSocketPedidos(cliente));
      socket.onopen = () => { espera = 1000; };
      socket.onmessage = (evento) => { try { recibir(JSON.parse(evento.data)); } catch { /* Descartar mensajes no JSON. */ } };
      socket.onclose = (evento) => {
        if (!cerrado && evento.code !== 1008) {
          temporizador = setTimeout(conectar, espera);
          espera = Math.min(espera * 2, 30000);
        }
      };
    }
    conectar();
    return () => { cerrado = true; clearTimeout(temporizador); socket?.close(); };
  }, [identidad, cliente]);
  const abrir = useCallback(async () => {
    const hasta = ultimo.current;
    const resultado = await reconocerAvisosPedidos(hasta, cliente);
    setEstado((anterior) => anterior.identidad === identidad ? { ...anterior, nuevo: resultado.hay_nuevos || ultimo.current > hasta,
      mensaje: resultado.hay_nuevos || ultimo.current > hasta ? anterior.mensaje : "" } : anterior);
  }, [identidad, cliente]);
  return { nuevo: estado.identidad === identidad && estado.nuevo,
    avisoId: estado.avisoId,
    mensaje: estado.identidad === identidad ? estado.mensaje : "", revision: estado.revision,
    abrir, cerrar: () => setEstado((anterior) => ({ ...anterior, mensaje: "" })) };
}
