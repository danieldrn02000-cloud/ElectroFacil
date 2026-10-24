// Validaciones del alta: conservar el registro como texto hasta comprobar sus dígitos.
export function validarRegistroCliente(datos, anioActual = new Date().getFullYear()) {
  const registro = String(datos.registro ?? "").trim();
  if (!/^[0-9]{8}$/.test(registro)) {
    return "El registro debe contener exactamente 8 dígitos numéricos.";
  }

  // Los dos primeros dígitos representan el año 20XX; el límite de seis años es inclusivo.
  const anioIngreso = 2000 + Number(registro.slice(0, 2));
  if (anioIngreso < anioActual - 6) {
    return `El registro es de ${anioIngreso}; solo se admiten registros desde ${anioActual - 6}.`;
  }
  if (anioIngreso > anioActual) {
    return "El año del registro no puede ser posterior al año actual.";
  }

  // Letras Unicode para permitir acentos y ñ, con espacios en nombres compuestos.
  const soloLetras = /^\p{L}+(?: +\p{L}+)*$/u;
  if (!soloLetras.test(String(datos.nombre ?? "").trim().normalize("NFC"))) {
    return "El nombre debe contener solamente letras y espacios entre palabras.";
  }
  if (!soloLetras.test(String(datos.apellidos ?? "").trim().normalize("NFC"))) {
    return "Los apellidos deben contener solamente letras y espacios entre palabras.";
  }

  // Dominio exacto: no aceptar @ceti.mx.otro-dominio ni texto que solo contenga ceti.mx.
  const correo = String(datos.correo ?? "").trim();
  /*  /.../ delimita una expresion regular de JavaScript
  ^ inicio del texto
  [^@\s]: un caracter que no sea @ ni un espacio en blanco 
  +@ceti: que contenga ese texto y que tenga un punto mx
  $ es el final del texto
  i = ignorar diferencias entre mayusculas y minusculas
  test devuelve true si el texto cumple el patro y false si no
  */
  if (!/^[^@\s]+@ceti\.mx$/i.test(correo)) {
    return "Ingresa un correo institucional que termine en @ceti.mx.";
  }

  // Comprobar el registro completo en el identificador, no en el dominio.
  //recorre arreglo y rompe hasta que sale @
  if (!correo.split("@")[0].includes(registro)) {
    return "El correo institucional debe incluir tu número de registro.";
  }
  return "";
}
