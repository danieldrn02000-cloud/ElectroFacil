import { peticion } from './clienteHttp.js';

export function obtenerInformeSemanal(semana, signal) {
  const consulta = semana ? `?semana=${encodeURIComponent(semana)}` : '';
  return peticion(`/informes/semanal${consulta}`, { signal, cache: 'no-store' }, 'No se pudo cargar el informe semanal.');
}
