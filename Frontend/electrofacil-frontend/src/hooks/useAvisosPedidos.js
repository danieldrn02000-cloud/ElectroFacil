import { conectarAvisos } from "../services/canalAvisos.js";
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
  const [revisionStock, setRevisionStock] = useState(0);
  const ultimo = useRef(0);
  const procesador = useRef(null);
  //verifica identidad
  const cliente = sesion?.rol === "cliente";
  const identidad = sesion ? `${sesion.rol}:${sesion.usuario_registro ?? sesion.registro}` : null;
  useEffect(() => {
    if (!identidad) return;
    let cerrado = false;
    ultimo.current = 0;

    function recibir(dato) {
      if (cerrado || dato.tipo === "latido") return;
      if (dato.tipo === "stock" || dato.sincronizar_stock) {
        setRevisionStock((revision) => revision + 1);
        if (dato.tipo === "stock") return;
      }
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
    const desconectar = conectarAvisos(urlSocketPedidos(cliente),
      (signal) => obtenerAvisosPedidos(cliente, { signal }), recibir);
    return () => { cerrado = true; procesador.current = null; desconectar(); };
  }, [identidad, cliente, agregarAviso, retirarGrupo]);
  const abrir = useCallback(async () => {
    const hasta = ultimo.current;
    const resultado = await reconocerAvisosPedidos(hasta, cliente);
    if (procesador.current?.identidad === identidad) procesador.current.recibir({ ...resultado, tipo: "lectura" });
    setEstado((anterior) => anterior.identidad === identidad ? { ...anterior, nuevo: (cliente ? (resultado.hay_listos ?? resultado.hay_nuevos) : resultado.hay_nuevos) || ultimo.current > hasta } : anterior);
  }, [identidad, cliente]);
  return { nuevo: estado.identidad === identidad && estado.nuevo,
    revision: estado.revision, revisionStock, abrir };
}
