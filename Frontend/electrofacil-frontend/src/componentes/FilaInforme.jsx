import Boton from "./Boton.jsx";
// Resumen de un informe existente; el botón queda visible sin abrir ni descargar archivos.
export default function FilaInforme({ informe }) {
  return <article className="informe-fila">
    <dl>
      <div><dt>Periodo:</dt><dd>{informe.desde} a {informe.hasta}</dd></div>
      <div><dt>Tipo:</dt><dd>{informe.tipo}</dd></div>
      <div><dt>Creado el:</dt><dd>{informe.fecha}</dd></div>
    </dl>
    <Boton type="button" disabled title="Visualización del PDF pendiente">Ver informe</Boton>
  </article>;
}
