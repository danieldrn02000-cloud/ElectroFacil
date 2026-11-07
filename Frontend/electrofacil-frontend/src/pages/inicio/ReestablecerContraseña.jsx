import FormularioPassword from "../../componentes/cuenta/FormularioPassword.jsx";

// Pantalla pública protegida por la autorización breve que produce el código verificado.
export default function ReestablecerContraseña({ accion }) {
  return (
    <main className="password-pagina password-recuperacion">
      <FormularioPassword
        accion={accion}
        restablecer
        cancelar={() => accion("cancelar-recuperacion")}
      />
    </main>
  );
}
