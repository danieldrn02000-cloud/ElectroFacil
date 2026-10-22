//if (e.currentTarget.reportValidity()) accion("registrar", datos);
import { useState } from "react";
import { Acceso, Campo } from "../../componentes/componentes.jsx";

export default function Registro({ accion, volver }) {
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);

  async function enviar(e) {
    e.preventDefault();

    const formulario = e.currentTarget;
    const datos = Object.fromEntries(new FormData(formulario));
    setError("");

    //validacion de datos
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

    setEnviando(true);

    //utilizar accion
    try {
      await accion("registrar", {
        registro: Number(datos.registro),
        nombre: datos.nombre.trim(),
        apellidos: datos.apellidos.trim(),
        correo: datos.correo.trim(),
        password_hash: datos.password,
      });
    } catch (error) {
      setError(error.message || "No se pudo crear la cuenta.");
    } finally {
      setEnviando(false);
    }
  }

  return (
    <Acceso onVolver={volver} bloqueoVolver={enviando}>
      <form className="formulario registro" onSubmit={enviar}>
        <Campo name="registro" placeholder="Registro" required />
        <Campo name="nombre" placeholder="Nombre" required />
        <Campo name="apellidos" placeholder="Apellido(s)" required />

        <Campo
          name="correo"
          placeholder="Correo institucional"
          type="email"
          required
        />

        <Campo
          name="password"
          placeholder="Contraseña"
          type="password"
          autoComplete="new-password"
          minLength={8}
          aria-describedby="ayuda-password"
          required
        />

        <Campo
          name="confirmacion"
          placeholder="Confirmar contraseña"
          type="password"
          autoComplete="new-password"
          required
        />

        {error && (
          <p className="error-formulario" role="alert">
            {error}
          </p>
        )}

        <button type="submit" disabled={enviando}>
          {enviando ? "Creando cuenta..." : "Crear cuenta"}
        </button>
      </form>
    </Acceso>
  );
}
