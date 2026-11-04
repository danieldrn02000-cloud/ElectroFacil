import { useRef, useState } from "react";
import { validarContrasena } from "../utils/validarContrasena.js";

// Estado del alta administrativa; ningún usuario se crea antes de confirmar el correo del autor.
export function useAltaUsuario(accion) {
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);
  const enCurso = useRef(false);
  
  async function enviar(evento) {
    evento.preventDefault();
    if (enCurso.current) return;
    const datos = Object.fromEntries(new FormData(evento.currentTarget));
    const fallo = validarContrasena(datos.password);

    if (fallo) { setError(fallo); return; }
    if (datos.password !== datos.confirmacion) { setError("Las contraseñas no coinciden."); return; }
    if (!/^[0-9]+$/.test(datos.registro) || Number(datos.registro) > 2147483647 || Number(datos.registro) <= 0) {
      setError("Introduce un registro válido, formado únicamente por números."); return;
    }

    enCurso.current = true; setEnviando(true); setError("");
    try {
      await accion("guardar-usuario", {
        registro: Number(datos.registro), nombre: datos.nombre.trim(), apellidos: datos.apellidos.trim(),
        correo: datos.correo.trim(), rol: datos.rol, password_hash: datos.password,
      });
    } catch (fallo) { setError(fallo.message || "No se pudo solicitar el alta."); }
    finally { enCurso.current = false; setEnviando(false); }
  }
  return { error, enviando, enviar };
}
