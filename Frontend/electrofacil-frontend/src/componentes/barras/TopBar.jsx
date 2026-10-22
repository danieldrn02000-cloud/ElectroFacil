import { useState } from "react";

export default function TopBar({ rol, navegar, buscar }) {
    const [texto, setTexto] = useState("");
    return (
        <header className="topbar">
        <button
            onClick={() => navegar(rol === "cliente" ? "Principal" : "Panel")}
        >
            Panel Principal
        </button>
        <form
            className="busqueda"
            onSubmit={(e) => {
            e.preventDefault();
            buscar(texto);
            }}
        >
            <input
            aria-label="Buscar productos"
            placeholder="Buscar..."
            value={texto}
            onChange={(e) => setTexto(e.target.value)}
            />
            <button className="buscar" aria-label="buscar" type="submit">
            Buscar
            </button>
        </form>

        {rol === "cliente" ? (
            <>
            <button onClick={() => navegar("MisPedidos")}>mis pedidos</button>
            <button onClick={() => navegar("Carrito")}>carrito</button>
            </>
        ) : (
            <>
                <button onClick={() => navegar("Panel")}>Panel del {rol}</button>
                <button onClick={() => navegar("Carrito")}>carrito</button>
            </>
        )}
        </header>
    );
}
