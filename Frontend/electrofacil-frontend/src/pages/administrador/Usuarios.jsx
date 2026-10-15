import React, { useState } from "react";
export default function Usuarios({ usuarios, accion }) {
    const [estado, setEstado] = useState("activo");
    return (
        <>
        <div className="encabezado">
            <h1>Usuarios</h1>
            <label>
            estado:
            <select value={estado} onChange={(e) => setEstado(e.target.value)}>
                <option value="activo">ACTIVO</option>
                <option value="suspendido">SUSPENDIDO</option>
                <option value="">TODOS</option>
            </select>
            </label>
        </div>
        <div className="lista">
            {usuarios
            .filter((u) => !estado || u.activo === (estado === "activo"))
            .map((u) => (
                <article className="fila" key={u.id}>
                <div className="identificador">{u.registro}</div>
                <div>
                    <strong>{u.nombre}</strong>
                    <p>Fecha de registro: {u.fecha}</p>
                    <p>Sesión creada en: {u.sesion || "Cerrada"}</p>
                </div>
                <div>
                    <p>Sesión cierra en: {u.cierra}</p>
                    <p>{u.correo}</p>
                    <div className="acciones">
                    <button
                        disabled={!u.sesion}
                        onClick={() => accion("revocar-sesion", u)}
                    >
                        cerrar sesión
                    </button>
                    <button onClick={() => accion("suspender-usuario", u)}>
                        {u.activo ? "Suspender" : "Reactivar"}
                    </button>
                    </div>
                </div>
                </article>
            ))}
        </div>
        </>
    );
}
