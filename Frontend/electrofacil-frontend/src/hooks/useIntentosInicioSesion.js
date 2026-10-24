import { useCallback, useEffect, useRef, useState } from "react";

// Política visual: solo se persisten cantidades y fechas, nunca credenciales.
//clave es el nombre con el que se guarda el estado en sessionStorage,p para localizar esos datos
//SessionStorage conserva texto durante la vida de esa pestaña y sobrevive a una recarga, para almacenarlo se convierte a JSON
const MAX_INTENTOS = 10; //define maximo de intentos 
const CLAVE = "electrofacil:intentos-inicio-sesion"; 
const DURACION_BLOQUEO = 2 * 60 * 1000;   //120000 milisegundos, asi porque Date.now() asi trabaja
const vacio = () => ({ fallos: 0, bloqueadoHasta: 0 }); //se genera el estado inicial

//leer Estado valida que lo recuperado tenga sentido
function leerEstado() {
  try {
    const estado = JSON.parse(sessionStorage.getItem(CLAVE)); 
    if (
      !estado ||
      !Number.isInteger(estado.fallos) ||  //valida que los fallos sean un numero entero
      estado.fallos < 0 ||
      estado.fallos > MAX_INTENTOS
    )
      return vacio();  //si no son validos los datos se regresa vacio
    if (!Number.isFinite(estado.bloqueadoHasta) || estado.bloqueadoHasta < 0)
      return vacio();
    if (estado.bloqueadoHasta > 0 && estado.bloqueadoHasta <= Date.now())
      return vacio();
     //si el bloqueo ya termino devuelve un estado vacio
    if (estado.fallos === MAX_INTENTOS && !estado.bloqueadoHasta)
      return vacio();
    return estado;
  } catch {
    return vacio();
  }
}

export function useIntentosInicioSesion() {
  // Estado compartido durante la vida de la pestaña, incluso al recargar o volver.
  const [estado, setEstado] = useState(leerEstado);  //fallos y fecha limite que react utiliza para renderizar
  const [ahora, setAhora] = useState(Date.now); //hora utilizada para actualizar la cuenta regresiva visible
  const actual = useRef(estado); //ultimo estado disponible inmediato para los manejadores

  //mantiene actualizados el ref, el estado visual y el almacenamiento
  //callback es una funcion entregada a otra funcion que esta la utilize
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
    if (!estado.bloqueadoHasta) return; //ni no hay bloqueo no ejecuta aun.

    function actualizarReloj() {
      const instante = Date.now();
      setAhora(instante);
      if (instante >= estado.bloqueadoHasta) guardar(vacio()); //cuando se supera la fecha limite, se pone vacio
    }
    actualizarReloj(); 
    const intervalo = setInterval(actualizarReloj, 1000);  //Intervalo de un segundo
    return () => clearInterval(intervalo);
  }, [estado.bloqueadoHasta, guardar]);

  // Comprobación inmediata también para Enter y eventos anteriores al render.
  function estaBloqueado() {
    return actual.current.bloqueadoHasta > Date.now();
  }

  function registrarFallo() {
    if (estaBloqueado()) return; //si esta bloqueado no cuenta
    
    const expirado = actual.current.bloqueadoHasta > 0;
    //math.min impide que se sumen mas intentos
    const fallos = Math.min(
      (expirado ? 0 : actual.current.fallos) + 1,
      MAX_INTENTOS,
    );
    guardar({
      fallos,
      bloqueadoHasta:
        fallos === MAX_INTENTOS ? Date.now() + DURACION_BLOQUEO : 0,
    });
  }

  //calculo de segundos restantes, ceil redondea hacia arriba
  const segundosRestantes = Math.max(
    0,
    Math.ceil((estado.bloqueadoHasta - ahora) / 1000),
  );
  return {
    bloqueado: segundosRestantes > 0,
    segundosRestantes,
    intentosRestantes: MAX_INTENTOS - estado.fallos,
    estaBloqueado,
    registrarFallo,
    reiniciar: () => guardar(vacio()),
  };
}
