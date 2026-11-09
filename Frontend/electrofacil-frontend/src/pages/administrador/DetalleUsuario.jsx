import { useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import ListaSesiones from "../../componentes/ListaSesiones.jsx";
import DatosSesion from "../../componentes/DatosSesion.jsx";

// Acciones administrativas conectadas al estado real y las sesiones guardadas en el backend.
export default function DetalleUsuario({ seleccion: usuario, accion, navegar, sesiones }) {
  const [error, setError] = useState("");
  const [ocupado, setOcupado] = useState(false);
  const [rolesAbiertos, setRolesAbiertos] = useState(false);
  const restringido = ["suspendido", "baja"].includes(usuario.estado);
  
  async function ejecutar(nombre, datos = usuario) {
    if (ocupado) return;

    setError(""); setOcupado(true);
    try { await accion(nombre, datos); setRolesAbiertos(false); }
    catch (fallo) { setError(fallo.message || "No se pudo completar la operación."); }
    finally { setOcupado(false); }
  }
 
 return <section className="interfaz perfil-pagina perfil-administracion">
    <div className="encabezado">
      <h1>Sesión de {usuario.nombre} {usuario.apellidos}</h1>
      <Boton disabled={ocupado} onClick={() => navegar("Usuarios")}>Volver a usuarios</Boton>
    </div>
    
    <div className="perfil-layout">
      <div className="perfil-principal">
        <DatosSesion usuario={usuario} />
        <Boton className={`perfil-cerrar ${restringido ? "sancion-anular" : "sancion-cerrar"}`}
          disabled={ocupado} onClick={() => ejecutar(restringido ? "reactivar-usuario" : "revocar-sesion")}>
          {restringido ? "Anular baja/suspensión" : "Cerrar sesión del usuario"}
        </Boton>
      
      </div>
      <div className="perfil-accesos">
      {!restringido && <>
        <Boton className="sancion-peligro" disabled={ocupado} onClick={() => ejecutar("suspender-usuario")}>Suspender usuario</Boton>
        <Boton className="sancion-peligro" disabled={ocupado} onClick={() => ejecutar("baja-usuario")}>Dar de baja</Boton>
        <Boton disabled={ocupado} onClick={() => accion("ver-pedidos-usuario", usuario)}>Ver pedidos</Boton>
        <Boton disabled={ocupado} onClick={() => accion("ver-reembolsos-usuario", usuario)}>Ver reembolsos</Boton>
      </>}
        <div className="selector-rol" onKeyDown={(e) => { if (e.key === "Escape") setRolesAbiertos(false); }}>
          <Boton disabled={ocupado} aria-expanded={rolesAbiertos} aria-controls="roles-disponibles" onClick={() => setRolesAbiertos(!rolesAbiertos)}>Cambiar rol ↑</Boton>
          {rolesAbiertos && <div id="roles-disponibles" className="roles-desplegados" role="group" aria-label="Roles disponibles">
            {["cliente", "trabajador", "administrador"].map((r) => <Boton key={r} disabled={ocupado || r === usuario.rol}
              aria-pressed={r === usuario.rol} onClick={() => ejecutar("cambiar-rol-usuario", { registro: usuario.registro, rol: r })}>{r === usuario.rol ? `${r} (actual)` : r}</Boton>)}
          </div>}
        </div>
      </div>
    </div>
    
    {error && <p className="error-formulario" role="alert">{error}</p>}
    <ListaSesiones sesiones={sesiones} registro={usuario.registro} />
  </section>;
}
