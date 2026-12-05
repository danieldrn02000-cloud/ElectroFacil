import Boton from "../Boton.jsx";
import IconoCarrito from "./IconoCarrito.jsx";
import { useState } from "react";

export default function TopBar({
  rol,
  navegar,
  buscar,
  buscando = false,
  pedidoListo = false,
  menuMovilAbierto,
  abrirMenuMovil,
}) {
  const [texto, setTexto] = useState("");
  return (
    <header className="topbar">
      <Boton
        type="button"
        className="abrir-categorias-movil"
        aria-haspopup="dialog"
        aria-expanded={menuMovilAbierto}
        aria-controls="menu-categorias-movil"
        onClick={abrirMenuMovil}
      >
        <svg
          viewBox="0 0 24 24"
          aria-hidden="true"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
        >
          <path d="M4 6h16M4 12h16M4 18h16" />
        </svg>
        Categorías
      </Boton>
      <a
        className="marca-electrofacil"
        href="/Principal"
        aria-label="ElectroFácil, página principal"
        onClick={(evento) => {
          if (evento.button !== 0 || evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey) return;
          evento.preventDefault();
          navegar("Principal");
        }}
      >
        Electro<span>Fácil</span>
      </a>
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
        <Boton
          cargando={buscando}
          className="buscar"
          aria-label={buscando ? "Buscando productos" : "buscar"}
          type="submit"
          disabled={buscando}
        >
          {buscando ? "Buscando..." : "Buscar"}
        </Boton>
      </form>

      {rol === "cliente" ? (
        <Boton
          className={
            pedidoListo ? "topbar-pedidos mis-pedidos-listos" : "topbar-pedidos"
          }
          onClick={() => navegar("MisPedidos")}
        >
          Mis pedidos
        </Boton>
      ) : (
        <Boton className="topbar-panel" onClick={() => navegar("Panel")}>
          Panel del {rol}
        </Boton>
      )}
      <Boton
        className="boton-carrito-topbar"
        aria-label="Carrito"
        title="Carrito"
        onClick={() => navegar("Carrito")}
      >
        <span className="carrito-medida" aria-hidden="true">
          carrito
        </span>
        <IconoCarrito />
      </Boton>
    </header>
  );
}
