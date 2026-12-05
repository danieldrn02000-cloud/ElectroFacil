import { useEffect, useId, useRef } from "react";
import Boton from "../Boton.jsx";
import { formatearFechaPedido } from "../../utils/fechaPedido.js";

export default function InformacionPedido({ pedido, cerrar }) {
  const dialogo = useRef(null); //conserva la referncia el elemento <dialog>
  const titulo = useId(); 
  
  //abre y cierra el dialogo:
  useEffect(() => {
    const ventana = dialogo.current; //guarda el elemento actualmente enfocado
    const anterior = document.activeElement;  
    ventana.showModal(); //abre el diálogo
    
    //al desmontar...
    return () => {
      ventana.close(); //se cierra el dialogo
      if (anterior?.isConnected) anterior.focus?.(); //devuelve el foco al elemento anterior
    };
  }, []);

  const fecha = (valor) =>
    valor ? formatearFechaPedido(valor) : "Se mostrará cuando corresponda.";
  
  return (
    <dialog
      ref={dialogo}
      className="informacion-pedido"
      aria-labelledby={titulo}
      onCancel={(evento) => {
        evento.preventDefault();
        cerrar();
      }}
    >
      <header>
        <h2 id={titulo}>Fechas y condiciones de tu pedido</h2>
        <Boton
          className="informacion-pedido-cerrar"
          aria-label="Cerrar información del pedido"
          onClick={cerrar}
        >
          ×
        </Boton>
      </header>
      <dl>
        <div>
          <dt>Fecha de creación</dt>
          <dd>
            {fecha(pedido.creado_en)}. Es el momento cuando tu pedido fue creado</dd>
        </div>
        <div>
          <dt>Recolección programada</dt>
          <dd>
            {pedido.fecha_programada
              ? `${fecha(pedido.fecha_programada)}. Es el horario que elegiste; espera el aviso de que tu pedido está listo antes de recogerlo.`
              : "No aplica: este pedido no tiene recolección programada."}
          </dd>
        </div>
        {pedido.fecha_programada && (
          <>
            <div>
              <dt>Pedido listo</dt>
              <dd>
                {fecha(pedido.listo_en)}. Esta fecha indica cuándo el personal
                terminó de preparar tus productos. Desde ese momento puedes usar
                el QR o el código de seis dígitos para recogerlos, también
                durante la prórroga.
              </dd>
            </div>
            <div>
              <dt>Fecha límite de recolección</dt>
              <dd>
                {fecha(pedido.limite_prorroga)}. Puedes recoger el pedido hasta esa fecha y hora, incluida la prórroga.
              </dd>
              <dt>Recordatorios de recolección</dt>
              <dd>
                Se te enviarán correos de recordatorio cuando:
                <ul>
                  <li>Una hora después de que esté listo</li>
                  <li>Tu pedido siga pendiente después de entrar en prórroga</li>
                  <li>Dos horas antes de que sea cancelado por limite de prorroga</li>
                </ul>
              </dd>
            </div>

          </>
        )}
      </dl>
      <p>
        Nuestro horario es de lunes a viernes, de 8:00 am a 5 pm.
      </p>
      <ul>
        <li>
          Puedes cancelar mientras el pedido no esté entregado y no
          tengas un pago en proceso.
        </li>
        <li>
          Puedes reprogramar una sola vez un pedido mientras aún no haya sido entregado,
          ten en cuenta que tendras que esperar a que el personal vuelva a prepararlo.
        </li>
        <li>
          Puedes cambiar tu método de pago, utilizando Mercado Pago
        </li>
        <li>
          Al entregar o cancelar el pedido, el QR y el código de recolección
          dejan de ser válidos.
        </li>
        <li>
          Si el pago aparece en espera de devolución, genera el código en el detalle
          del pedido y preséntalo en mostrador para recibir el dinero en efectivo.
          El personal registra la entrega al validar el código.
        </li>
        <li>
          Para un producto de un pedido pagado y entregado, puedes enviar una solicitud
          de reembolso desde el pedido. El personal revisa la solicitud y puedes
          seguirla en Mis reembolsos.
        </li>
      </ul>
      <Boton className="informacion-pedido-entendido" onClick={cerrar}>
        Entendido
      </Boton>
    </dialog>
  );
}
