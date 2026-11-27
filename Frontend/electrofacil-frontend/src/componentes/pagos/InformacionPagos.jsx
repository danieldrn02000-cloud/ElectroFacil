import DialogoInformacion from "../DialogoInformacion.jsx";

export default function InformacionPagos({ mostrador = false, cerrar }) {
  return (
    <DialogoInformacion titulo="Información sobre pagos" cerrar={cerrar}>
      {mostrador ? (
        <>
          <h3>Pago en mostrador</h3>
          <p>Selecciona efectivo o tarjeta según el medio utilizado por el cliente.
            Confirma la venta únicamente después de recibir el pago y entregar los productos.</p>
        </>
      ) : (
        <>
          <h3>Pagar en tienda al recoger</h3>
          <p><b>Pagarás al recoger tu pedido en mostrador</b>, mientras tanto tu pago está pendiente (puedes cambiar tu método de pago y pagar en linea).
             Puedes pagar con efectivo o con tarjeta en terminal</p>
          <h3>Pagar en línea con Mercado Pago</h3>
          <p>Pagarás en la <b>pasarela de Mercado Pago</b></p>
          <p>Espera mientras tu pago se procesa, y una vez que tu pago haya sido exitoso, se crea tu pedido</p>
          <p>Si regresas sin haber iniciado un pago, puedes volver al carrito y elegir
            otro método. Si el pago sigue pendiente, consulta su estado antes de intentar pagar otra vez.</p>
          <p>Si ves un cargo y aún no aparece tu pedido, contacta al personal con tu
            comprobante antes de realizar otro pago.</p>
        </>
      )}
      <h3>Reembolsos</h3>
      <p>Si consideras que te entregamos un producto defectuoso, puedes iniciar una <b>solicitud de reembolso</b>,
        revisa que tu producto no pertenezca a la lista de categorias que no aplican a reembolso. 
        Después lleva tu producto a tienda para su revisión y espera a que el pesonal dictaminé si tu solictud es aceptada o denegada.
        </p>
      <p>Los reembolsos aprobados se entregan en efectivo en mostrador, incluso si
        pagaste en línea. Lleva el código de seis dígitos que aparece en los detalles del reembolso.</p>
    </DialogoInformacion>
  );
}
