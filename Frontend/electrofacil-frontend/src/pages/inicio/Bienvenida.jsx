import Boton from "../../componentes/Boton.jsx";

import { Acceso } from "../../componentes/componentes.jsx";
export default function Bienvenida({ navegar }) {
  return (
    <Acceso className="acceso-bienvenida">
      <h1>¡Bienvenido a Electro<strong>Facil</strong>!</h1>
      <h2><b>Sencillez para tus <strong>prácticas</strong></b></h2>
      <p className="descripcion">¿Cansado de hacer filas en <strong>Cetrionic</strong> o no saber el nombre o especificaciones de algún componente?</p>
      <p className="descripcion">ElectroFacil nace para solucionar estos problemas y apoyar a la <strong>comunidad del CETI Colomos</strong>
      </p>
      
      <ul>
        <p>Con ElectroFacil podrás:</p> 
        <hr></hr>
        <li>Crear<strong> pedidos</strong></li>
        <li>Consultar el inventario en <strong>tiempo real</strong></li>
        <li>Realizar <strong>sugerencias</strong></li>
        <li><strong>¡Y mucho más!</strong></li>
      </ul>
      <Boton
        className="siguiente"
        aria-label="Continuar"
        onClick={() => navegar("Acceso")}
      >
        →
      </Boton>
    </Acceso>
  );
}
