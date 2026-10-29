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
    <section className="interfaz perfil-pagina">
      <div className="encabezado">
        <h1>
          Sesión de {usuario.nombre} {usuario.apellidos}
        </h1>
        <button onClick={() => navegar("Usuarios")}>Volver a usuarios</button>
      </div>

      <div className="perfil-layout">
        <div className="perfil-principal">
          <DatosSesion usuario={usuario} />
          <button
            className="perfil-cerrar"
            onClick={() => accion("revocar-sesion", usuario)}
          >
            Cerrar sesión del usuario
          </button>
        </div>

        <div className="perfil-accesos">
          <button onClick={() => accion("suspender-usuario", usuario)}>
            Suspender usuario
          </button>
          <button onClick={() => accion("baja-usuario", usuario)}>
            Dar de baja
          </button>
          <button onClick={() => accion("ver-pedidos-usuario", usuario)}>
            Ver pedidos
          </button>
          <button onClick={() => accion("ver-reembolsos-usuario", usuario)}>
            Ver reembolsos
          </button>
        </div>
        
      </div>
      <ListaSesiones sesiones={sesiones} registro={usuario.registro} />
    </section>
  );
}
