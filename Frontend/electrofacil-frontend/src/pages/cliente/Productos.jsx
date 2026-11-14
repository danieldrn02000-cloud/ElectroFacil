import Categoria from "./Categoria.jsx";

// Listado general reutilizando el catálogo y habilitando gestión solo para personal.
export default function Productos(props) {
  return (
    
    <Categoria
      {...props}
      seleccion={{ nombre: "Productos" }}
      todos
      personal={["trabajador", "administrador"].includes(props.rol)}
    />

    
  );
}
