import Boton from "../Boton.jsx";
import { useState } from "react";

export default function TopBar({ rol, navegar, buscar, buscando = false }) {
    const [texto, setTexto] = useState("");
    return (
        <header className="topbar">
        <Boton
            onClick={() => navegar(rol === "cliente" ? "Principal" : "Panel")}
        >
            ElectroFacil
        </Boton>
        <form
            className="busqueda"
            aria-busy={buscando}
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
            <Boton cargando={buscando} className="buscar" aria-label={buscando ? "Buscando productos" : "buscar"} type="submit" disabled={buscando}>
            {buscando ? "Buscando..." : "Buscar"}
            </Boton>
        </form>

        {rol === "cliente" ? (
            <>
            <Boton onClick={() => navegar("MisPedidos")}>mis pedidos</Boton>
            <Boton onClick={() => navegar("Carrito")}>carrito</Boton>
            </>
        ) : (
            <>
                <Boton onClick={() => navegar("Panel")}>Panel del {rol}</Boton>
                <Boton onClick={() => navegar("Carrito")}>carrito</Boton>
            </>
        )}
        </header>
    );
}
