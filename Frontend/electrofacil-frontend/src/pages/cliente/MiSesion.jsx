import { useMiSesion } from "../../hooks/useMiSesion.js";
import { formatearFecha } from "../../utils/formatearFecha.js";

export default function MiSesion({ navegar, accion, invalidarSesion }) {
const { perfil: usuario, cargando, error, reintentar } = useMiSesion(invalidarSesion);

// Carga y recuperación: no sustituir el perfil real por datos ficticios.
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

// Perfil público y fechas de cuenta/sesión recibidas del backend autenticado.
return (
    <>
        <h1>
            Sesión de {usuario.nombre} {usuario.apellidos}
        </h1>

        <p>Registro: {usuario.registro}</p>
        <p>Correo: {usuario.correo}</p>
        <p>Rol: {usuario.rol}</p>
        <p>Estado: {usuario.estado}</p>
        <p>Cuenta creada el {formatearFecha(usuario.cuenta_creada_en)}</p>
        <p>Sesión iniciada el {formatearFecha(usuario.sesion_creada_en)}</p>
        <p>Tipo de sesión: {usuario.tipo_sesion}</p>
        <p>Última actividad: {formatearFecha(usuario.ultima_actividad_en)}</p>
        <p>Expira el {formatearFecha(usuario.expira_en)}</p>

        <div className="dos-columnas botones-sesion">
            <button onClick={() => accion("cambiar-contrasena")}>
                Cambiar contraseña
            </button>
            <button onClick={() => navegar("MisPedidos")}>Mis pedidos</button>
            <button onClick={() => navegar("MisReembolsos")}>Mis reembolsos</button>
            <button onClick={() => accion("cerrar-sesion")}>Cerrar sesión</button>
        </div>
    </>
);
}
