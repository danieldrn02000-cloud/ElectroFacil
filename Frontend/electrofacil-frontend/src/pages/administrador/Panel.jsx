import React from "react";
import { Menu } from "../../componentes/componentes.jsx";
export default function Panel({ navegar }) {
    return (
        <Menu
        navegar={navegar}
        items={[
            ["PEDIDOS", "Pedidos"],
            ["REEMBOLSOS", "Reembolsos"],
            ["INVENTARIO", "Inventario"],
            ["ADMINISTRAR USUARIOS", "Usuarios"],
        ]}
        />
    );
}
