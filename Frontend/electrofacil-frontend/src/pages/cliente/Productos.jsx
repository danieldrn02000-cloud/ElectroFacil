import Categoria from "./Categoria.jsx";

// Listado general reutilizando la presentación de catálogo, sin botones nuevos.
export default function Productos(props) {
  return <Categoria {...props} seleccion={{ nombre: "Productos" }} todos personal={false} />;
}
