import React from "react";
import { Menu } from "../../componentes/componentes.jsx";
export default function Inventario({ navegar }) {
  return (
    <section className="inventario-pagina">
      <h1>Inventario</h1>
      <Menu
        navegar={navegar}
        items={[
          ["NUEVO ABASTECIMIENTO", "NuevoAbastecimiento"],
          ["NUEVA CATEGORÍA", "AnadirCategoria"],
          ["NUEVO PRODUCTO", "AnadirProducto"],
          ["VER HISTORIAL", "Historial"],
          ["VER INFORMES", "Informes"],
        ]}
      />
    </section>
  );
}
