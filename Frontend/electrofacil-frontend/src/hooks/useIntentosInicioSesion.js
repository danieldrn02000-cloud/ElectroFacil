import { useCallback, useEffect, useRef, useState } from "react";

// Política visual: solo se persisten cantidades y fechas, nunca credenciales.
const CLAVE = "electrofacil:intentos-inicio-sesion";
const MAX_INTENTOS = 10;
const DURACION_BLOQUEO = 2 * 60 * 1000;
const vacio = () => ({ fallos: 0, bloqueadoHasta: 0 });

function leerEstado() {
  try {
    const estado = JSON.parse(sessionStorage.getItem(CLAVE));
    if (!estado || !Number.isInteger(estado.fallos) || estado.fallos < 0 || estado.fallos > MAX_INTENTOS) return vacio();
    if (!Number.isFinite(estado.bloqueadoHasta) || estado.bloqueadoHasta < 0) return vacio();
    if (estado.bloqueadoHasta > 0 && estado.bloqueadoHasta <= Date.now()) return vacio();
    if (estado.fallos === MAX_INTENTOS && !estado.bloqueadoHasta) return vacio();
    return estado;
  } catch {
    return vacio();
  }
}

export function useIntentosInicioSesion() {
  // Estado compartido durante la vida de la pestaña, incluso al recargar o volver.
  const [estado, setEstado] = useState(leerEstado);
  const [ahora, setAhora] = useState(Date.now);
  const actual = useRef(estado);

  const guardar = useCallback((nuevo) => {
    actual.current = nuevo;
    setEstado(nuevo);
    setAhora(Date.now());
    try {
      sessionStorage.setItem(CLAVE, JSON.stringify(nuevo));
    } catch {
      // Si el navegador impide almacenar datos, el bloqueo sigue en memoria.
    }
  }, []);

  // Cuenta regresiva basada en la hora límite: no depende de ticks exactos.
  useEffect(() => {
    if (!estado.bloqueadoHasta) return;
    function actualizarReloj() {
      const instante = Date.now();
      setAhora(instante);
      if (instante >= estado.bloqueadoHasta) guardar(vacio());
    }
    actualizarReloj();
    const intervalo = setInterval(actualizarReloj, 1000);
    return () => clearInterval(intervalo);
  }, [estado.bloqueadoHasta, guardar]);

  // Comprobación inmediata también para Enter y eventos anteriores al render.
  function estaBloqueado() {
    return actual.current.bloqueadoHasta > Date.now();
  }

  function registrarFallo() {
    if (estaBloqueado()) return;
    const expirado = actual.current.bloqueadoHasta > 0;
    const fallos = Math.min((expirado ? 0 : actual.current.fallos) + 1, MAX_INTENTOS);
    guardar({
      fallos,
      bloqueadoHasta: fallos === MAX_INTENTOS ? Date.now() + DURACION_BLOQUEO : 0,
    });
  }

  const segundosRestantes = Math.max(0, Math.ceil((estado.bloqueadoHasta - ahora) / 1000));
  return {
    bloqueado: segundosRestantes > 0,
    segundosRestantes,
    intentosRestantes: MAX_INTENTOS - estado.fallos,
    estaBloqueado,
    registrarFallo,
    reiniciar: () => guardar(vacio()),
  };
}
