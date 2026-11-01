import Boton from "../../componentes/Boton.jsx";
import ListaSesiones from "../../componentes/ListaSesiones.jsx";
import DatosSesion from "../../componentes/DatosSesion.jsx";

// Acciones administrativas visibles, todavía sin integración de negocio.
export default function DetalleUsuario({
  seleccion: usuario,
  accion,
  navegar,
  sesiones,
}) {
  return (
    <section className="interfaz perfil-pagina perfil-administracion">
      <div className="encabezado">
        <h1>
          Sesión de {usuario.nombre} {usuario.apellidos}
        </h1>
        <Boton onClick={() => navegar("Usuarios")}>Volver a usuarios</Boton>
      </div>

      <div className="perfil-layout">
        <div className="perfil-principal">
          <DatosSesion usuario={usuario} />
          <Boton
            className="perfil-cerrar"
            onClick={() => accion("revocar-sesion", usuario)}
          >
            Cerrar sesión del usuario
          </Boton>
        </div>

        <div className="perfil-accesos">
          <Boton onClick={() => accion("suspender-usuario", usuario)}>
            Suspender usuario
          </Boton>
          <Boton onClick={() => accion("baja-usuario", usuario)}>
            Dar de baja
          </Boton>
          <Boton onClick={() => accion("ver-pedidos-usuario", usuario)}>
            Ver pedidos
          </Boton>
          <Boton onClick={() => accion("ver-reembolsos-usuario", usuario)}>
            Ver reembolsos
          </Boton>
        </div>
        
      </div>
      <ListaSesiones sesiones={sesiones} registro={usuario.registro} />
    </section>
  );
}
