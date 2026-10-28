// Canal de sesión: comunica fallos de autenticación sin importar React ni la navegación.
const suscriptores = new Set(); //set es una colección de variable que no adminite elementos repetidos. En este caso guarda funciones
let versionSesion = 0; //sirve para distinguir funciones nuevas y antiguas

//se suscribe al aviso, callback es una funcio que se recibe como argumento para ejecutarla más tarde
export function observarSesionPerdida(callback) {
  suscriptores.add(callback);
  return () => suscriptores.delete(callback);  //permite cancelar la suscripcion y retira del set la misma función que se habia guardado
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
