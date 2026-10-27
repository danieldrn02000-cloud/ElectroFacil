// Canal de sesión: comunica fallos de autenticación sin importar React ni la navegación.
const suscriptores = new Set();
let versionSesion = 0;

export function observarSesionPerdida(callback) {
  suscriptores.add(callback);
  return () => suscriptores.delete(callback);
}

// Versionar la identidad evita que una respuesta antigua cierre un login más reciente.
export function obtenerVersionSesion() {
  return versionSesion;
}

export function confirmarSesion() {
  versionSesion += 1;
}

export function notificarSesionPerdida(version) {
  if (version !== versionSesion) return;
  versionSesion += 1;
  suscriptores.forEach((callback) => callback());
}
