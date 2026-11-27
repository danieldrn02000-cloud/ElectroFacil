import { formatearFecha, formatearFechaCalendario } from "../utils/formatearFecha.js";

// Información de cuenta y sesión compartida por perfil y administración.
export default function DatosSesion({ usuario }) {
    const campos = [
        ["Registro", usuario.registro], ["Correo", usuario.correo],
        ["Rol", usuario.rol], ["Estado", usuario.estado],
        ...(usuario.suspendido_hasta ? [["Suspendido hasta", formatearFechaCalendario(usuario.suspendido_hasta)]] : []),
        ["Cuenta creada el", formatearFecha(usuario.cuenta_creada_en)],
        ["Sesión iniciada el", formatearFecha(usuario.sesion_creada_en)],
        ["Última actividad", formatearFecha(usuario.ultima_actividad_en)],
        ["Fecha de expiración de sesión: ", formatearFecha(usuario.expira_en)],
    ];
    return <dl className="datos-ficha">{campos.map(([nombre, valor]) => (
        <div key={nombre}><dt>{nombre}</dt><dd>{nombre === "Estado" ? <span className="estado-usuario" data-estado={usuario.estado}>{valor}</span> : valor ?? "—"}</dd></div>
    ))}</dl>;
}
