import { useEffect, useId, useRef } from "react";
import Boton from "../Boton.jsx";

export default function InformacionPagos({ mostrador = false, cerrar }) {
  const dialogo = useRef(null);
  const titulo = useId();
  useEffect(() => {
    const ventana = dialogo.current;
    const anterior = document.activeElement;
    ventana.showModal();
    return () => {
      ventana.close();
      if (anterior?.isConnected) anterior.focus?.();
    };
  }, []);

  return (
    <dialog ref={dialogo} className="informacion-pagos" aria-labelledby={titulo}
      onCancel={(evento) => { evento.preventDefault(); cerrar(); }}>
      <header>
        <h2 id={titulo}>Información sobre pagos</h2>
        <Boton type="button" className="informacion-pagos-cerrar"
          aria-label="Cerrar información sobre pagos" onClick={cerrar}>×</Boton>
      </header>
      {mostrador ? (
        <>
          <h3>Pago en mostrador</h3>
          <p>Selecciona efectivo o tarjeta según el medio utilizado por el cliente.
            Confirma la venta únicamente después de recibir el pago y entregar los productos.</p>
        </>
      ) : (
        <>
          <h3>Pagar en tienda al recoger</h3>
          <p>Tu pedido se crea con el pago pendiente. Paga en mostrador cuando recojas
            tus productos y espera el aviso de que tu pedido está listo.</p>
          <h3>Pagar en línea con Mercado Pago</h3>
          <p>El botón de Mercado Pago abre la pasarela en esta misma pestaña.
            Tu pedido se crea cuando confirmamos que el pago fue aprobado.</p>
          <p>Al regresar, espera el resultado en la pantalla de procesamiento.
            Regresar o cerrar la pasarela no confirma ni cancela un cobro.</p>
          <p>Si regresas sin haber iniciado un pago, puedes volver al carrito y elegir
            otro método. Si el pago sigue pendiente, consulta su estado antes de intentar pagar otra vez.</p>
          <p>Si ves un cargo y aún no aparece tu pedido, contacta al personal con tu
            comprobante antes de realizar otro pago.</p>
        </>
      )}
      <h3>Reembolsos</h3>
      <p>Los reembolsos aprobados se entregan en efectivo en mostrador, incluso si
        pagaste en línea. Lleva el código de seis dígitos que aparece en los detalles del reembolso.</p>
      <Boton type="button" className="informacion-pagos-entendido" onClick={cerrar}>Entendido</Boton>
    </dialog>
  );
}
