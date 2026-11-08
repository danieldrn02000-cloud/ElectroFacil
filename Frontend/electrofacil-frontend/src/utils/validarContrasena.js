// La API vuelve a aplicar esta regla; aquí permite corregir el formulario sin una petición.
export function validarContrasena(password) {
  return password.length >= 8 &&
    password.length <= 128 &&
    /\p{L}/u.test(password) &&
    /[0-9]/.test(password)
    ? ""
    : "Ingresa de 8 a 128 caracteres, al menos una letra y un número.";
}
