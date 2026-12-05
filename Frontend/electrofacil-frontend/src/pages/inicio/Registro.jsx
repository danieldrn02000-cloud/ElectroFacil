import CampoContrasena from "../../componentes/acceso/CampoContrasena.jsx";
import Boton from "../../componentes/Boton.jsx";
import { useRef, useState } from "react";
import { Acceso, Campo } from "../../componentes/componentes.jsx";
import { validarRegistroCliente } from "../../utils/validarRegistroCliente.js";

export default function Registro({ accion, volver }) {
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);
  const enCurso = useRef(false);

  async function enviar(e) {
    e.preventDefault();
    if (enCurso.current) return;

    const formulario = e.currentTarget;
    const datos = Object.fromEntries(new FormData(formulario));
    setError("");

    //validacion de datos
    const errorDatos = validarRegistroCliente(datos);
    if (errorDatos) {
      setError(errorDatos);
      return;
    }

    if (datos.password.length < 8 || !/\p{L}/u.test(datos.password) || !/[0-9]/.test(datos.password)) {
      setError(
        "La contraseña debe tener al menos 8 caracteres, al menos un numero y una letra",
      );
      return;
    }

    if (datos.password !== datos.confirmacion) {
      setError("Las contraseñas no coinciden.");
      return;
    }

    enCurso.current = true;
    setEnviando(true);

    //utilizar accion
    try {
      await accion("registrar", {
        registro: Number(datos.registro),
        nombre: datos.nombre.trim().normalize("NFC"),
        apellidos: datos.apellidos.trim().normalize("NFC"),
        correo: datos.correo.trim(),
        password_hash: datos.password,
      });
    } catch (error) {
      // El alta definitiva se realiza en la pantalla de verificación.
      setError(error.message || "No se pudo crear la cuenta.");
    } finally {
      enCurso.current = false;
      setEnviando(false);
    }
  }

  return (
    <Acceso imagen={4} titulo="REGISTRO" onVolver={volver} bloqueoVolver={enviando}>
      <form className="formulario registro" onSubmit={enviar} aria-labelledby="titulo-acceso" noValidate aria-busy={enviando}>
        <Campo titulo="Registro" name="registro" placeholder="Ingresa tu registro institucional" inputMode="numeric" required />
        <Campo titulo="Nombre" name="nombre" placeholder="Nombre" required />
        <Campo titulo="Apellido(s)" name="apellidos" placeholder="Apellido(s)" required />

        <Campo
          titulo="Correo institucional" name="correo"
          placeholder="Ingresa tu correo institucional"
          type="email"
          required
        />

        <CampoContrasena
          titulo="Contraseña" name="password"
          placeholder="Ingresa al menos 8 caracteres, entre ellos al menos una letra y un numero"
          autoComplete="new-password"
          minLength={8}
          aria-describedby="ayuda-password"
          required
        />

        <CampoContrasena
          titulo="Verificar contraseña" name="confirmacion"
          placeholder="Vuelve a escribir tu contraseña"
          autoComplete="new-password"
          required
        />

        {error && (
          <p className="error-formulario" role="alert">
            {error}
          </p>
        )}

        <Boton type="submit" cargando={enviando} disabled={enviando}>
          {enviando ? "Enviando código..." : "Registrarse"}
        </Boton>

      </form>
    </Acceso>
  );
}
