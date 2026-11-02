import Boton from "../../componentes/Boton.jsx";

import { Acceso } from "../../componentes/componentes.jsx";
export default function Bienvenida({ navegar }) {
  return (
    <Acceso className="acceso-bienvenida">
      <h1>¡Bienvenido a Electro<strong>Facil</strong>!</h1>
      <h2><b>Sencillez para tus prácticas</b></h2>
      <p className="descripcion">¿Cansado de hacer filas en Cetrionic o no saber el nombre de algún componente?</p>
      <p className="descripcion">ElectroFacil es un sitio web creado para la comunidad del CETI Colomos.</p>
      
      <ul>
        <p>Con ElectroFacil podrás:</p> 
        <hr></hr>
        <li>Crear<strong> pedidos</strong></li>
        <li>Consultar el inventario en <strong>tiempo real</strong></li>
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
