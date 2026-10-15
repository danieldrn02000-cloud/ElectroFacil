import React from "react"
export default function MiSesion({ usuario, navegar, accion }) {
return (
    <>
        <h1>
            Sesión de {usuario.nombre} {usuario.apellidos}
        </h1>

        <p>Registro: {usuario.registro}</p>
        <p>Correo: {usuario.correo}</p>
        <p>Creada el {usuario.fecha}</p>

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
