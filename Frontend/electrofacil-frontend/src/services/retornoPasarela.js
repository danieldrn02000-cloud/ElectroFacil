import { abandonarCheckout } from "./checkout.js";

// Distinguir un regreso real de un render de la misma página mientras se abre la pasarela.
const CLAVE = "electrofacil:retorno-checkout";
const documento = `${Date.now()}:${Math.random()}`; // Identificador local, sin función de autenticación.
let regresoBFCache = false; 

//permite para comprobar si el código se esta ejecutando en el navedaor o en un entorno de servidor
if (typeof window !== "undefined")
  window.addEventListener("pageshow", (evento) => {
    if (evento.persisted) regresoBFCache = true;
  });
const pendientes = new Map();


function marcaActual() {
  try {
    //obtiene el item de clave actual
    const marca = JSON.parse(sessionStorage.getItem(CLAVE));
    return typeof marca?.id === "string" ? marca : null;
  } catch {
    return null;
  }
}

export function registrarSalidaPasarela(id) {
  regresoBFCache = false;

  try {
    //guarda clave, e id y documento en json en localstorage
    sessionStorage.setItem(CLAVE, JSON.stringify({ id, documento }));
  } catch {
    throw new Error(
      "No pudimos preparar el regreso al carrito. Permite el almacenamiento del sitio y vuelve a intentarlo.",
    );
  }
}
export function leerRetornoPasarela() {
  const marca = marcaActual();
  return marca && (marca.documento !== documento || regresoBFCache)
    ? marca.id
    : null;
}
export function resolverRetornoPasarela(id) {
  if (!pendientes.has(id)) {
    
    let marca = null;
    try {
      marca = sessionStorage.getItem(CLAVE);
    } catch {
      /* La propiedad se verifica en el backend. */
    }
    
    const promesa = abandonarCheckout(id)
      .then((resultado) => {
        try {
          if (marca !== null && sessionStorage.getItem(CLAVE) === marca)
            sessionStorage.removeItem(CLAVE);
        } catch {
          /* No ocultar un resultado financiero confirmado por un fallo de almacenamiento. */
        }
        return resultado;
      })
      .finally(() => pendientes.delete(id));
    pendientes.set(id, promesa);
  }
  return pendientes.get(id);
}
