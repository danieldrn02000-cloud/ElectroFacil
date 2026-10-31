import Boton from "./Boton.jsx";
import SkeletonPagina from "./carga/SkeletonPagina.jsx";
// Estado de la consulta reutilizado por el catálogo y la barra lateral.
export default function EstadoCategorias({ cargandoCategorias, errorCategorias, reintentarCategorias, compacto = false, pagina = "Principal" }) {
  if (cargandoCategorias) return <SkeletonPagina pagina={pagina} compacto={compacto} mensaje="Cargando categorías..." />;
  if (errorCategorias) return (
    <div>
      <p role="alert">{errorCategorias.message}</p>
      <Boton type="button" onClick={reintentarCategorias}>Reintentar categorías</Boton>
    </div>
  );
  return null;
}
