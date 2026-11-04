import { useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import ListaSesiones from "../../componentes/ListaSesiones.jsx";
import DatosSesion from "../../componentes/DatosSesion.jsx";

// Acciones administrativas conectadas al estado real y las sesiones guardadas en el backend.
export default function DetalleUsuario({ seleccion: usuario, accion, navegar, sesiones }) {
  const [error, setError] = useState("");
  const [ocupado, setOcupado] = useState(false);
  const restringido = ["suspendido", "baja"].includes(usuario.estado);
  
  async function ejecutar(nombre) {
    if (ocupado) return;

    setError(""); setOcupado(true);
    try { await accion(nombre, usuario); }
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
      {!restringido && <div className="perfil-accesos">
        <Boton className="sancion-peligro" disabled={ocupado} onClick={() => ejecutar("suspender-usuario")}>Suspender usuario</Boton>
        <Boton className="sancion-peligro" disabled={ocupado} onClick={() => ejecutar("baja-usuario")}>Dar de baja</Boton>
        <Boton disabled={ocupado} onClick={() => accion("ver-pedidos-usuario", usuario)}>Ver pedidos</Boton>
        <Boton disabled={ocupado} onClick={() => accion("ver-reembolsos-usuario", usuario)}>Ver reembolsos</Boton>
      </div>}
    </div>
    
    {error && <p className="error-formulario" role="alert">{error}</p>}
    <ListaSesiones sesiones={sesiones} registro={usuario.registro} />
  </section>;
}
