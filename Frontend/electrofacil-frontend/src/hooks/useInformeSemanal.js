import { useEffect, useState } from 'react';
import { obtenerInformeSemanal } from '../services/informes.js';

// Consultar al entrar o elegir una semana; sin temporizadores, sondeo ni descarga del historial.
export function useInformeSemanal(identidad) {
  const [semana, setSemana] = useState('');
  const [revision, setRevision] = useState(0);
  const [estado, setEstado] = useState(null);
  useEffect(() => {
    const controlador = new AbortController();
    obtenerInformeSemanal(semana, controlador.signal)
      .then((informe) => { if (!controlador.signal.aborted) setEstado({ identidad, semana, revision, informe }); })
      .catch((error) => { if (!controlador.signal.aborted) setEstado({ identidad, semana, revision, error }); });
    return () => controlador.abort();
  }, [semana, revision, identidad]);
  const actual = estado?.identidad === identidad && estado.semana === semana && estado.revision === revision ? estado : null;
  return { informe: actual?.informe, error: actual?.error, cargando: !actual, semana, setSemana,
    actualizar: () => setRevision((r) => r + 1) };
}
