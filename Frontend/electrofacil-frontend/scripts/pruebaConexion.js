//archivo para probar conexion con backend
const registro= 26300102
const nombre = "Matias"
const apellidos = "Hernandez"
const correo = "a26300102@ceti.mx"
const password= "12345678"

// scripts/probarRegistro.js
const respuesta = await fetch("http://192.168.100.220:8000/usuarios/", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    registro: Number(registro),
    nombre: nombre,
    apellidos: apellidos,
    correo: correo,
    password_hash: password,
  }),
});

const contenido = await respuesta.text();
console.log(respuesta.status, contenido);

if (!respuesta.ok) process.exitCode = 1;