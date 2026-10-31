import Boton from "../../componentes/Boton.jsx";
import React, { useState } from "react";
import { Imagen } from "../../componentes/componentes.jsx";

// El trabajador usa el mismo acomodo de filas, con un resumen distinto.
export default function Carrito({
    items,
    cambiarCantidad,
    quitar,
    confirmar,
    mostrador = false,
}) {
    const [metodo, setMetodo] = useState("virtual");
    const [fecha, setFecha] = useState("");
    const [hora, setHora] = useState("");
    const [minuto, setMinuto] = useState("");
    const total = items.reduce(
        (suma, item) => suma + item.precio * item.cantidad,
        0,
    );

    function enviar(evento) {
        evento.preventDefault();
        if (!items.length) return;
        confirmar({
        metodo: mostrador ? "fisico" : metodo,
        fecha: mostrador ? null : fecha,
        hora: mostrador ? null : `${hora}:${minuto}`,
        });
    }

    return (
        <div className="carrito-layout">
        <section>
            <h1>{mostrador ? "carrito para pedido en mostrador" : "carrito"}</h1>
            <div className="lista" tabIndex={0} role="region" aria-label="Items del carrito">
            {items.length === 0 && <p>El carrito está vacío.</p>}
            {items.map((item) => (
                <article className="carrito-fila" key={item.id}>
                <Imagen src={item.imagen} />
                <div className="carrito-datos">
                    <p>{item.nombre}</p>
                    <div className="carrito-cantidad">
                    <span>Cantidad: {item.cantidad}</span>
                    <Boton
                        type="button"
                        aria-label={`Aumentar ${item.nombre}`}
                        onClick={() => cambiarCantidad(item.id, 1)}
                    >
                        +
                    </Boton>
                    <Boton
                        type="button"
                        aria-label={`Disminuir ${item.nombre}`}
                        disabled={item.cantidad <= 1}
                        onClick={() => cambiarCantidad(item.id, -1)}
                    >
                        -
                    </Boton>
                    </div>
                    <p>Subtotal: ${(item.precio * item.cantidad).toFixed(2)}</p>
                </div>
                <Boton type="button" onClick={() => quitar(item.id)}>
                    quitar
                </Boton>
                </article>
            ))}
            </div>
        </section>
        <form className="carrito-resumen" onSubmit={enviar}>
            <h1>resumen</h1>
            <div className="recuadro">
            <p>Total: ${total.toFixed(2)}</p>
            <p>Método de pago:</p>
            {mostrador ? (
                <p className="metodo-fijo">físico</p>
            ) : (
                <>
                <div className="metodos">
                    <label>
                    <input
                        type="radio"
                        name="metodo"
                        value="virtual"
                        checked={metodo === "virtual"}
                        onChange={(e) => setMetodo(e.target.value)}
                    />
                    virtual
                    </label>
                    <label>
                    <input
                        type="radio"
                        name="metodo"
                        value="manual"
                        checked={metodo === "manual"}
                        onChange={(e) => setMetodo(e.target.value)}
                    />
                    manual
                    </label>
                </div>
                <p>Programa horario de recolección</p>
                <label className="fecha-carrito">
                    Fecha:{" "}
                    <input
                    aria-label="Fecha de recolección"
                    type="date"
                    required
                    value={fecha}
                    onChange={(e) => setFecha(e.target.value)}
                    />
                </label>
                <div className="hora-carrito">
                    <label>
                    hh
                    <input
                        type="number"
                        min="0"
                        max="23"
                        placeholder="hh"
                        required
                        value={hora}
                        onChange={(e) => setHora(e.target.value)}
                    />
                    </label>
                    <span>:</span>
                    <label>
                    mm
                    <input
                        type="number"
                        min="0"
                        max="59"
                        placeholder="mm"
                        required
                        value={minuto}
                        onChange={(e) => setMinuto(e.target.value)}
                    />
                    </label>
                </div>
                </>
            )}
            </div>
            <Boton className="continuar-carrito" disabled={!items.length}>
            {mostrador ? "Continuar" : "Continuar / pagar"}
            </Boton>
        </form>
        </div>
    );
}
