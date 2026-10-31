import Boton from "../../componentes/Boton.jsx";
import SkeletonPagina from "../../componentes/carga/SkeletonPagina.jsx";

import { useMiSesion } from "../../hooks/useMiSesion.js";
import DatosSesion from "../../componentes/DatosSesion.jsx";

export default function MiSesion({ navegar, accion, invalidarSesion }) {
const { perfil: usuario, cargando, error, reintentar } = useMiSesion(invalidarSesion);

// Carga y recuperación del perfil autenticado.
if (cargando) return <SkeletonPagina pagina="MiSesion" mensaje="Cargando datos de tu sesión..." />;
if (error) return (
    <>
        <h1>Mi sesión</h1>
        <p className="error-formulario" role="alert">{error.message}</p>
        <div className="acciones">
            {error.status === 401 ? (
                <Boton onClick={() => navegar("IniciarSesion", null, true)}>Ir a iniciar sesión</Boton>
            ) : (
                <Boton onClick={reintentar}>Reintentar</Boton>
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
                <Boton className="perfil-cerrar" onClick={() => accion("cerrar-sesion")}>Cerrar sesión</Boton>
            </div>
            <nav className="perfil-accesos" aria-label="Opciones de mi sesión">
                <Boton onClick={() => accion("cambiar-contrasena")}>Cambiar contraseña</Boton>
                <Boton onClick={() => navegar("MisPedidos")}>Mis pedidos</Boton>
                <Boton onClick={() => navegar("MisPagos")}>Mis pagos</Boton>
                <Boton onClick={() => navegar("MisReembolsos")}>Mis reembolsos</Boton>
                {usuario.rol === "cliente" && <Boton onClick={() => navegar("AnadirSugerencia")}>Sugerencias</Boton>}
            </nav>
        </div>

    </section>
);
}
