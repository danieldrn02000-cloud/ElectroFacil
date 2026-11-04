import Boton from "../../componentes/Boton.jsx";
import advertencia from "../../assets/icons/iconoAdvertenciaRojo.svg";
import { useMotivoSuspensionBaja } from "../../hooks/useMotivoSuspensionBaja.js";

// La misma pantalla representa una suspensión temporal o una baja sin vencimiento.
export default function MotivoSuspensionBaja({ seleccion: usuario, accionUsuario = "suspender", accion, navegar }) {
  const baja = accionUsuario === "baja";
  const tipo = baja ? "baja" : "suspender";
  const { error, enviando, enviar } = useMotivoSuspensionBaja(accion, usuario, tipo);
  
  return <section className="interfaz motivo-sancion">
    <h1>ESTÁS A PUNTO DE {baja ? "DAR DE BAJA" : "SUSPENDER"} A {usuario.nombre} {usuario.apellidos}</h1>
    
    <form onSubmit={enviar} aria-busy={enviando}>
      <div className="motivo-sancion-opciones">

        {baja ? <div className="advertencia-baja">
          <img src={advertencia} alt="" aria-hidden="true" />
          <p>Al dar de baja un usuario, este no podrá, de manera permanente, iniciar sesión.</p>
        </div> : <label className="periodo-suspension">
          <span>Periodo de suspensión del usuario (máx. 30 días):</span>
          
          <span><select name="dias" aria-label="Periodo de suspensión en días" defaultValue="1" disabled={enviando} required>
            {Array.from({ length: 30 }, (_, i) => <option key={i + 1} value={i + 1}>{i + 1}</option>)}
          </select> Días</span>
        </label>}

        <Boton className="cancelar-sancion" type="button" disabled={enviando} onClick={() => navegar("DetalleUsuario", { id: usuario.registro })}>Cancelar</Boton>
      </div>
      
      <label className="motivo-sancion-campo">
        <span>INGRESA EL MOTIVO DE SUSPENSIÓN / BAJA</span>
        <textarea name="motivo" aria-label="Motivo de suspensión o baja" maxLength={2000} required disabled={enviando} />
      </label>
      
      {error && <p className="error-formulario" role="alert">{error}</p>}
      <Boton className="continuar-sancion" type="submit" cargando={enviando} disabled={enviando}>{enviando ? "Aplicando decisión y enviando aviso..." : "CONTINUAR"}</Boton>
    </form>
  </section>;
}
