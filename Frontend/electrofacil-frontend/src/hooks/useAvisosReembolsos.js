import { conectarAvisos } from "../services/canalAvisos.js";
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
    let cerrado = false;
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
    const desconectar = conectarAvisos(urlSocketReembolsos(),
      (signal) => obtenerAvisosReembolsos({ signal }), recibir);
    return () => { cerrado = true; procesador.current = null; desconectar(); };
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
