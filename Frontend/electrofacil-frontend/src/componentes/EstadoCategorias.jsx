import Boton from "./Boton.jsx";
// Estado de la consulta reutilizado por el catálogo y la barra lateral.
export default function EstadoCategorias({ cargandoCategorias, errorCategorias, reintentarCategorias }) {
  if (cargandoCategorias) return <p role="status">Cargando categorías...</p>;
  if (errorCategorias) return (
    <div>
      <p role="alert">{errorCategorias.message}</p>
      <Boton type="button" onClick={reintentarCategorias}>Reintentar categorías</Boton>
    </div>
  );
  return null;
}
