import { useCallback, useEffect, useRef, useState } from "react";
import {
  obtenerAvisosReembolsos,
  reconocerAvisosReembolsos,
} from "../services/reembolsosPersonal.js";
import { urlSocketReembolsos } from "../services/clienteHttp.js";
import { mensajesReembolsos } from "../utils/avisosReembolsos.js";

// Canal del personal, cursor propio y la misma cola visual que los avisos existentes.
export function useAvisosReembolsos(sesion, agregar, retirarGrupo) {
  const identidad =
    sesion && ["trabajador", "administrador"].includes(sesion.rol)
      ? `${sesion.rol}:${sesion.usuario_registro ?? sesion.registro}`
      : null;
  const [estado, setEstado] = useState({ identidad: null, revision: 0 });
  const ultimo = useRef(0);
  const procesador = useRef(null);
  
  useEffect(() => {
    if (!identidad) return;
    let cerrado = false,
      socket,
      temporizador,
      espera = 1000;
    
    ultimo.current = 0;
    function recibir(dato) {
      if (
        cerrado ||
        dato.tipo === "latido" ||
        dato.hasta_evento < ultimo.current
      )
        return;
      
        const nuevo = dato.hasta_evento > ultimo.current;
      mensajesReembolsos(dato, ultimo.current).forEach(agregar);
      ultimo.current = dato.hasta_evento;
      
      setEstado((anterior) => ({
        identidad,
        revision: anterior.revision + (nuevo || dato.refrescar ? 1 : 0),
      }));
    }
    
    procesador.current = { identidad, recibir };
    obtenerAvisosReembolsos()
      .then(recibir)
      .catch(() => {});
    
    function conectar() {
      if (cerrado) return;
      
      socket = new WebSocket(urlSocketReembolsos());
      socket.onopen = () => {
        espera = 1000;
      };
      
      socket.onmessage = (evento) => {
        try {
          recibir(JSON.parse(evento.data));
        } catch {
          /* Ignorar mensajes inválidos. */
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
      procesador.current = null;
      clearTimeout(temporizador);
      socket?.close();
    };
  }, [identidad, agregar, retirarGrupo]);

  const abrir = useCallback(async () => {
    if (!identidad) return;
    
    const resultado = await reconocerAvisosReembolsos(ultimo.current);
    if (procesador.current?.identidad === identidad) {
      procesador.current.recibir(resultado);
      if (!resultado.hay_nuevos && ultimo.current <= resultado.hasta_evento)
        retirarGrupo("reembolsos");
    }
  }, [identidad, retirarGrupo]);
  return {
    abrir,
    revision: estado.identidad === identidad ? estado.revision : 0,
  };
}
