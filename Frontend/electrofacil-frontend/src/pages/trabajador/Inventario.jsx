import React from "react";
import { Menu } from "../../componentes/componentes.jsx";
import GestionCatalogo from "../../componentes/GestionCatalogo.jsx";
export default function Inventario({ navegar, categorias, productos, accion }) {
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
      <GestionCatalogo categorias={categorias} productos={productos} navegar={navegar} accion={accion} />
    </>
  );
}
