import Boton from "../../componentes/Boton.jsx";
import { useRef, useState } from "react";
import { Imagen } from "../../componentes/componentes.jsx";
import HorarioRecoleccion from "../../componentes/HorarioRecoleccion.jsx";
import ConfirmarEntrega from "../../componentes/ConfirmarEntrega.jsx";

// Misma lectura para cliente y personal; solo el personal puede confirmar una venta.
export default function Carrito({ items = [], carrito, carritoRevision, cambiarCantidad, quitar, confirmar, mostrador = false }) {
  const [metodo, setMetodo] = useState(mostrador ? "efectivo" : "fisico");
  const [fechaProgramada, setFechaProgramada] = useState("");
  const [confirmando, setConfirmando] = useState(false);
  const [ocupado, setOcupado] = useState(false);
  const bloqueo = useRef(false);
  const [error, setError] = useState("");
  const total = items.reduce((suma, i) => suma + Math.round(i.precio * 100) * i.cantidad, 0) / 100;
  const noDisponibles = items.some((i) => !i.producto.activo || !i.producto.categoria_activa || i.cantidad > i.producto.stock_disponible);
  async function modificar(operacion) {
    if (bloqueo.current) return;
    bloqueo.current = true; setOcupado(true); setError("");
    try { await operacion(); }
    catch (fallo) { setError(fallo.message); }
    finally { bloqueo.current = false; setOcupado(false); }
  }
  function enviar(e) {
    e.preventDefault();
    if (!items.length || ocupado || noDisponibles) return;
    if (mostrador) setConfirmando(true);
    else if (fechaProgramada) return modificar(() => confirmar({ carrito_id: carrito.id, revision: carritoRevision, fecha_programada: fechaProgramada }));
  }
  return <div className={`carrito-layout ${mostrador ? "carrito-mostrador" : "carrito-cliente"}`}>
    <section>
      <h1>{mostrador ? "Carrito para pedido en mostrador" : "Carrito"}</h1>
      {error && <p role="alert" className="error-formulario">{error}</p>}
      <div className="lista" tabIndex={0} role="region" aria-label="Items del carrito" aria-busy={ocupado}>
        {!items.length && <p>El carrito está vacío.</p>}
        {items.map((item) => <article className="carrito-fila" key={item.id}>
          <Imagen src={item.imagen} texto="Imagen del producto" />
          <div className="carrito-datos">
            <p>{item.nombre}</p>
            <div className="carrito-cantidad">
              <span>Cantidad: {item.cantidad}</span>
              <Boton type="button" aria-label={`Aumentar ${item.nombre}`} disabled={ocupado || confirmando || item.cantidad >= item.producto.stock_disponible || !item.producto.activo || !item.producto.categoria_activa}
                onClick={() => modificar(() => cambiarCantidad(item.id, 1))}>+</Boton>
              <Boton type="button" aria-label={`Disminuir ${item.nombre}`} disabled={ocupado || confirmando || item.cantidad <= 1}
                onClick={() => modificar(() => cambiarCantidad(item.id, -1))}>−</Boton>
            </div>
            <p>Subtotal: ${(Math.round(item.precio * 100) * item.cantidad / 100).toFixed(2)}</p>
            {(!item.producto.activo || !item.producto.categoria_activa || item.cantidad > item.producto.stock_disponible) && <p className="error-formulario">Revisa la cantidad o quita este producto: no hay existencias suficientes disponibles.</p>}
          </div>
          <Boton type="button" disabled={ocupado || confirmando} onClick={() => modificar(() => quitar(item.id))}>Quitar</Boton>
        </article>)}
      </div>
    </section>
    <form className="carrito-resumen" onSubmit={enviar}>
      <h1>Resumen</h1>
      <div className="recuadro">
        <p className="carrito-total"><strong>Total: ${total.toFixed(2)}</strong></p>
        <fieldset className="metodos-carrito" disabled={ocupado || confirmando}>
          <legend>Método de pago:</legend>
          {(mostrador ? [["efectivo", "Efectivo"], ["tarjeta", "Tarjeta"]] : [["fisico", "Pagar en tienda al recoger"]]).map(([valor, texto]) =>
            <label key={valor}><input type="radio" name="metodo" value={valor} checked={metodo === valor} onChange={() => setMetodo(valor)} />{texto}</label>)}
        </fieldset>
        {!mostrador && <HorarioRecoleccion onChange={setFechaProgramada} />}
      </div>
      <Boton type="submit" className="continuar-carrito" disabled={(!mostrador && !fechaProgramada) || !items.length || ocupado || confirmando || noDisponibles}>{mostrador ? "Finalizar pedido" : "Crear pedido físico"}</Boton>

    </form>
    {confirmando && <ConfirmarEntrega total={total} cerrar={() => setConfirmando(false)}
      confirmar={() => confirmar({ carrito_id: carrito.id, revision: carritoRevision, metodo })} />}
  </div>;
}
