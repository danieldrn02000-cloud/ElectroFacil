// El resumen llega por WebSocket. HTTP solo recupera avisos si falla o tarda el canal.
export function conectarAvisos(url, obtenerResumen, recibir) {
  let cerrado = false, socket, reconexion, respaldo, consulta;
  let espera = 1000, recepciones = 0;
  const controlador = new AbortController();

  function recuperar() {
    if (cerrado || consulta) return;
    const version = recepciones;
    consulta = Promise.resolve().then(() => obtenerResumen(controlador.signal))
      .then((dato) => {
        if (!cerrado && version === recepciones) recibir({ ...dato, tipo: 'resumen' });
      })
      .catch(() => { /* El siguiente intento de conexión recuperará el estado. */ })
      .finally(() => { consulta = null; });
  }

  function reintentar() {
    if (cerrado) return;
    recuperar();
    reconexion = setTimeout(conectar, espera);
    espera = Math.min(espera * 2, 30000);
  }

  function conectar() {
    if (cerrado) return;
    try { socket = new WebSocket(url); }
    catch { reintentar(); return; }
    respaldo = setTimeout(recuperar, 5000);
    socket.onmessage = (evento) => {
      let dato;
      try { dato = JSON.parse(evento.data); } catch { return; }
      if (dato.tipo === 'latido') return;
      if (dato.tipo === 'stock') {
        recibir(dato);
        return;
      }
      if (!Number.isSafeInteger(dato.hasta_evento)) return;
      clearTimeout(respaldo);
      espera = 1000;
      recepciones += 1;
      recibir(dato);
    };
    socket.onclose = (evento) => {
      clearTimeout(respaldo);
      if (!cerrado && evento.code !== 1008) reintentar();
    };
  }

  conectar();
  return () => {
    cerrado = true;
    controlador.abort();
    clearTimeout(reconexion);
    clearTimeout(respaldo);
    socket?.close();
  };
}
