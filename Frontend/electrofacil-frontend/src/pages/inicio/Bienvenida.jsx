import Boton from "../../componentes/Boton.jsx";

import { Acceso } from "../../componentes/componentes.jsx";
export default function Bienvenida({ navegar }) {
  return (
    <Acceso >
      <h1>¡Bienvenido a ElectroFacil!</h1>
      <h2>¡Sencillez para tus prácticas!</h2>
      <p>¿Cansado de hacer filas en Cetrionic o no saber el nombre de algún componente?</p>
      <p>ElectroFacil es un sitio web creado para la comunidad del CETI Colomos.</p>
      <p>Con ElectroFacil podrás crear pedidos, consultar el inventario y mucho más.</p>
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
