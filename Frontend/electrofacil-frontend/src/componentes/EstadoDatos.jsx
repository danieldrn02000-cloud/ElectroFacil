import Boton from "./Boton.jsx";
import SkeletonPagina from "./carga/SkeletonPagina.jsx";
// Mensajes de carga de datos: no son una comprobación adicional de autenticación.
export default function EstadoDatos({
  cargandoDatos,
  errorDatos,
  reintentarDatos,
  pagina,
}) {
  if (cargandoDatos) return <SkeletonPagina pagina={pagina} />;
  if (errorDatos)
    return (
      <div>
        <p role="alert">{errorDatos.message}</p>
        <Boton onClick={reintentarDatos}>Reintentar consulta</Boton>
      </div>
    );
  return null;
}
