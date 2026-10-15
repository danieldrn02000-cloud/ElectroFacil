import React from "react";
import { Menu } from "../../componentes/componentes.jsx";
export default function Inventario({ navegar }) {
  return (
    <>
      <h1>Inventario</h1>
      <Menu
        navegar={navegar}
        items={[
          ["Añadir producto", "AnadirProducto"],
          ["Añadir categoría", "AnadirCategoria"],
          ["Ver historial", "Historial"],
          ["Ver informes", "Informes"],
        ]}
      />
    </>
  );
}
