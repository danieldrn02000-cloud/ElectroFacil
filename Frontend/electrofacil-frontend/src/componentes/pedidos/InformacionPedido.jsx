import { useEffect, useId, useRef } from 'react';
import Boton from '../Boton.jsx';
import { formatearFechaPedido } from '../../utils/fechaPedido.js';

export default function InformacionPedido({ pedido, cerrar }) {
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
  const fecha = (valor) => valor ? formatearFechaPedido(valor) : 'Se mostrará cuando corresponda.';
  return <dialog ref={dialogo} className="informacion-pedido" aria-labelledby={titulo}
    onCancel={(evento) => { evento.preventDefault(); cerrar(); }}>
    <header><h2 id={titulo}>Fechas y condiciones de tu pedido</h2>
      <Boton className="informacion-pedido-cerrar" aria-label="Cerrar información del pedido" onClick={cerrar}>×</Boton>
    </header>
    <dl>
      <div><dt>Fecha de creación</dt><dd>{fecha(pedido.creado_en)}. Es el momento en que el sistema registró tu pedido.</dd></div>
      <div><dt>Recolección programada</dt><dd>{pedido.fecha_programada
        ? `${fecha(pedido.fecha_programada)}. Es el horario que elegiste; espera el aviso de que tu pedido está listo antes de recogerlo.`
        : 'No aplica: este pedido no tiene recolección programada.'}</dd></div>
      {pedido.fecha_programada && <>
      <div><dt>Pedido listo</dt><dd>{fecha(pedido.listo_en)}. Esta fecha indica cuándo el personal terminó de preparar tus productos. Desde ese momento puedes usar el QR o el código de seis dígitos para recogerlos, también durante la prórroga.</dd></div>
      <div><dt>Límite de retiro</dt><dd>{fecha(pedido.limite_retiro)}. Es el final del primer día hábil de recolección.</dd></div>
      <div><dt>Límite de prórroga</dt><dd>{fecha(pedido.limite_prorroga)}. Es el final del día hábil adicional; después el pedido puede cancelarse automáticamente.</dd></div>
      </>}
    </dl>
    <p>Los plazos se calculan de lunes a viernes, manteniendo la hora. Se toma la fecha de recolección programada o la fecha en que el pedido quedó listo, la que ocurra después. Por ejemplo, si la base es el viernes a las 17:00, el retiro vence el lunes y la prórroga el martes a las 17:00.</p>
    <ul>
      <li>Puedes cancelar mientras el pedido no esté entregado ni cancelado y no haya un pago en proceso que deba verificarse.</li>
      <li>Puedes reprogramar una sola vez un pedido pendiente, listo o en prórroga, antes de su límite final. Si ya estaba listo, vuelve a pendiente.</li>
      <li>El cambio a pago en línea está disponible para pedidos pendientes o listos que todavía no estén pagados. El método solo cambia al confirmar el pago.</li>
      <li>Al entregar o cancelar el pedido, el QR y el código de recolección dejan de ser válidos.</li>
      <li>Si el pedido se cancela por vencimiento y ya pagaste, puedes solicitar un reembolso desde el detalle. La devolución se realiza en efectivo, tras la aprobación del personal; no es automática.</li>
    </ul>
    <p>Las fechas se muestran en hora de Ciudad de México. Consulta siempre los límites exactos de tu pedido.</p>
    <Boton className="informacion-pedido-entendido" onClick={cerrar}>Entendido</Boton>
  </dialog>;
}
