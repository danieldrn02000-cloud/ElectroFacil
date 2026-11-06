import { useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import ConfirmarEntrega from "../../componentes/ConfirmarEntrega.jsx";

// Pantalla de entrega manual. No recopilar credenciales ni simular validaciones aún inexistentes.
export default function FinalizarPedido({ seleccion: pedido, accion, navegar }) {
  const [confirmando, setConfirmando] = useState(false);
  const [metodo, setMetodo] = useState("efectivo");
  const listo = pedido.estado === "listo" || (pedido.estado === "prorroga" && pedido.listo_en && pedido.detalles.every((d) => d.listo));
  return <section className="finalizacion-pedido">
    <h1>Finalización de pedido</h1>
    <p>Pedido #{pedido.id} · Total: ${pedido.total.toFixed(2)}</p>
    <Boton className="finalizacion-camara" disabled>Abrir cámara para identificar el QR</Boton>
    <div className="dos-columnas">
      <label>Alternativa, ingresa código de recolección<input placeholder="Código" disabled /></label>
      <label>Alternativa de emergencia, pídele al usuario que ingrese su contraseña<input type="password" placeholder="Ingresa tu contraseña como cliente" disabled autoComplete="off" /></label>
    </div>
    <p className="ayuda-entrega">La validación por cámara, código o contraseña aún no está configurada. Por ahora el personal confirma la entrega manualmente.</p>
    <fieldset className="pago-finalizacion"><legend>Pago físico recibido</legend>{["efectivo", "tarjeta"].map((m) => <label key={m}><input type="radio" name="pago-entrega" checked={metodo === m} onChange={() => setMetodo(m)} />{m === "efectivo" ? "Efectivo" : "Tarjeta"}</label>)}</fieldset>
    {!listo && <p role="status">Este pedido ya no está listo para entregar. Revisa su estado actualizado.</p>}
    <Boton className="finalizacion-entregar" disabled={!listo} onClick={() => setConfirmando(true)}>Marcar como “entregado”</Boton>
    <Boton className="finalizacion-volver" onClick={() => navegar("DetallePedido", pedido)}>Volver a detalles</Boton>
    {confirmando && <ConfirmarEntrega total={pedido.total} cerrar={() => setConfirmando(false)} confirmar={() => accion("entregar-pedido", { pedido, metodo })} />}
  </section>;
}
