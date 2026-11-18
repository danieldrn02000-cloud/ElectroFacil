import { useCallback, useEffect, useRef, useState } from "react";
import { obtenerAvisosPedidos, reconocerAvisosPedidos } from "../services/pedidos.js";
import { urlSocketPedidos } from "../services/clienteHttp.js";
import { mensajesPedidos } from "../utils/avisosPedidos.js";

// Un socket por identidad; el cursor persistente recupera pedidos recibidos durante la ausencia.
export function useAvisosPedidos(sesion, agregarAviso, retirarGrupo) {
  const [estado, setEstado] = useState({
    identidad: null,
    nuevo: false,
    revision: 0,
  });
  const ultimo = useRef(0);
  const procesador = useRef(null);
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
      mensajesPedidos(dato, ultimo.current, cliente).forEach(agregarAviso);
      
      if (cliente && !(dato.hay_listos ?? dato.hay_nuevos)) retirarGrupo("pedido-listo");
      if (cliente && !dato.hay_nuevos) retirarGrupo('pedido-cancelado');
      ultimo.current = id;
      setEstado((anterior) => ({ identidad, nuevo: cliente ? (dato.hay_listos ?? dato.hay_nuevos) : dato.hay_nuevos,
        revision: anterior.revision + (esNuevo || dato.refrescar ? 1 : 0) }));
    }
    procesador.current = { identidad, recibir };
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
    return () => { cerrado = true; procesador.current = null; clearTimeout(temporizador); socket?.close(); };
  }, [identidad, cliente, agregarAviso, retirarGrupo]);
  const abrir = useCallback(async () => {
    const hasta = ultimo.current;
    const resultado = await reconocerAvisosPedidos(hasta, cliente);
    if (procesador.current?.identidad === identidad) procesador.current.recibir({ ...resultado, tipo: "lectura" });
    setEstado((anterior) => anterior.identidad === identidad ? { ...anterior, nuevo: (cliente ? (resultado.hay_listos ?? resultado.hay_nuevos) : resultado.hay_nuevos) || ultimo.current > hasta } : anterior);
  }, [identidad, cliente]);
  return { nuevo: estado.identidad === identidad && estado.nuevo,
    revision: estado.revision, abrir };
}
