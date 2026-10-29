import ListaSesiones from "../../componentes/ListaSesiones.jsx";
import { useMiSesion } from "../../hooks/useMiSesion.js";
import DatosSesion from "../../componentes/DatosSesion.jsx";

export default function MiSesion({ navegar, accion, invalidarSesion, sesiones }) {
const { perfil: usuario, cargando, error, reintentar } = useMiSesion(invalidarSesion);

// Carga y recuperación del perfil autenticado.
if (cargando) return <p role="status">Cargando datos de tu sesión...</p>;
if (error) return (
    <>
        <h1>Mi sesión</h1>
        <p className="error-formulario" role="alert">{error.message}</p>
        <div className="acciones">
            {error.status === 401 ? (
                <button onClick={() => navegar("IniciarSesion", null, true)}>Ir a iniciar sesión</button>
            ) : (
                <button onClick={reintentar}>Reintentar</button>
            )}
        </div>
    </>
);

// Perfil a la izquierda y accesos alineados a la derecha, según el diseño.
return (
    <section className="interfaz perfil-pagina">
        <h1>Sesión de {usuario.nombre} {usuario.apellidos}</h1>
        <div className="perfil-layout">
            <div className="perfil-principal">
                <DatosSesion usuario={usuario} />
                <button className="perfil-cerrar" onClick={() => accion("cerrar-sesion")}>Cerrar sesión</button>
            </div>
            <nav className="perfil-accesos" aria-label="Opciones de mi sesión">
                <button onClick={() => accion("cambiar-contrasena")}>Cambiar contraseña</button>
                <button onClick={() => navegar("MisPedidos")}>Mis pedidos</button>
                <button onClick={() => navegar("MisPagos")}>Mis pagos</button>
                <button onClick={() => navegar("MisReembolsos")}>Mis reembolsos</button>
            </nav>
        </div>
        <ListaSesiones sesiones={sesiones} registro={usuario.registro} />
    </section>
);
}
