import FormularioPassword from "../../componentes/cuenta/FormularioPassword.jsx";

// Pantalla autenticada: no solicita ni envía códigos por correo.
export default function CambiarContraseña({ accion, navegar }) {
  return <div className="password-pagina"><FormularioPassword accion={accion} cancelar={() => navegar("MiSesion")} /></div>;
}
