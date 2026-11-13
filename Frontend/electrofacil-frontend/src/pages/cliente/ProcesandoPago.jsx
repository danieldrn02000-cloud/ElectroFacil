import { useEffect, useState, useRef } from "react";
import {
  consultarCheckout,
  reintentarCheckout,
  cancelarCheckout,
} from "../../services/checkout.js";
import Boton from "../../componentes/Boton.jsx";

// La URL de retorno solo identifica el intento: nunca acredita el pago.
//recibe id de seleccion y navegar
export default function ProcesandoPago({ idSeleccion, navegar }) {
  const [error, setError] = useState("");
  const [checkout, setCheckout] = useState(null);
  const [errorCancelacion,setErrorCancelacion] = useState('');
  const cancelacion = useRef(false);
  const consultaVersion = useRef(0);
  const [cancelando, setCancelando] = useState(false);
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    const controlador = new AbortController();
    const version = consultaVersion.current;
    let timer;

    async function consultar() {
      try {
        //resultado es la respuesta a consultar checkout con id seleccion 
        const resultado = await consultarCheckout(
          idSeleccion,
          controlador.signal,
        );
        //si se salio de la pagina regresar
        if (controlador.signal.aborted || version !== consultaVersion.current) return;
        
        if (cancelacion.current && !['cancelando','cancelado','revision'].includes(resultado.estado) && !resultado.pedido_id) return;
        setCheckout(resultado);
        setError("");
        //si hubo respuesta exitosa nos vamos a pedido realizado
        if (resultado.pedido_id) {
          navegar("PedidoRealizado", { id: resultado.pedido_id }, true);
          return;
        }
        if (resultado.estado === 'cancelado') { navegar('Carrito', null, true); return; }
        if (resultado.estado === 'revision') { setError('Se recibió un pago que requiere revisión del personal. No vuelvas a pagar.'); return; }
        //si no fue exitosa nos vamos a la pagina de fallo de pago
        if (resultado.estado === "fallido") {
          navegar("falloPago", { id: idSeleccion }, true);
          return;
        }
        //atrapamos errores del srevidor
      } catch (e) {
        if (controlador.signal.aborted || version !== consultaVersion.current) return;
        setError(e.message);
      }
      //consultamos cada 5 segundos
      timer = setTimeout(consultar, 5000);
    }
    consultar();

    //al retornar limpiamos el controlador y limpiamos el timer
    return () => {
      controlador.abort();
      clearTimeout(timer);
    };
  }, [idSeleccion, navegar, revision]);

  async function cancelar() {
    if (cancelando) return;
    consultaVersion.current += 1;
    cancelacion.current = true; setCancelando(true); setError(''); setErrorCancelacion('');
    try {
      const resultado = await cancelarCheckout(idSeleccion);
      setCheckout(resultado);
      if (resultado.pedido_id) { navegar('PedidoRealizado', {id: resultado.pedido_id}, true); return; }
      if (resultado.estado === 'cancelado') { navegar('Carrito', null, true); return; }
    } catch (e) { setErrorCancelacion(e.message); }
    finally { cancelacion.current = false; setCancelando(false); setRevision((r) => r + 1); }
  }

  return (
    <section className="resultado-checkout">
      <div className="espera-checkout" role="status">
        <span className="spinner-pago" aria-hidden="true" />
        <h1>
          {checkout?.estado === 'cancelando' ? 'Confirmando la cancelación de tu pago' : 'Esperando el resultado de tu pago'}
          <br />
          Por favor espera un momento…
        </h1>
      </div>
      <p>
        Estamos comprobando el resultado con Mercado Pago. Salir de esta página no
        confirma ni cancela el cobro.
      </p>
      {checkout?.estado === 'cancelando' && <p>Estamos cerrando el intento y comprobando que no haya un cobro aprobado. Puede tardar al menos un minuto; las reservas se liberarán al confirmar la cancelación.</p>}
      {checkout?.checkout_url && !['cancelando','revision'].includes(checkout.estado) && (
        <a
          href={checkout.checkout_url}
        >
          Abrir Mercado Pago
        </a>
      )}
      <Boton type="button" className="checkout-cancelar" onClick={cancelar}
        disabled={cancelando || ['cancelando','revision'].includes(checkout?.estado)} cargando={cancelando}
        textoCargando="Cancelando…">Cancelar proceso de pago</Boton>
      {(errorCancelacion || error) && (
        <p role="alert">{errorCancelacion || error} {checkout?.estado !== "revision" && "Se volverá a consultar el resultado."}</p>
      )}
    </section>
  );
}

//interfaz de fallo de pago, recibimos idSeleccion y navegamos
export function FalloPago({ idSeleccion, navegar }) {
  const [error, setError] = useState("");
  
  // Reabrir la pasarela en esta misma pestaña.
  async function reintentar() {
    
    try {
      //obtenemos intento de reintentar checkout, le mandamos idSeleccion
      const intento = await reintentarCheckout(idSeleccion);
    
      // Si el pago ya se confirmó, mostrar el pedido existente.
      if (intento.pedido_id) {
        navegar("PedidoRealizado", { id: intento.pedido_id });
        return;
      }
      // Conservar la ruta de recuperación y salir hacia Mercado Pago.
      navegar("ProcesandoPago", { id: idSeleccion }, true);
      window.location.assign(intento.checkout_url);
    } catch (e) {
      setError(e.message);
    }
  }
  
  return (
    <section className="resultado-checkout">
      <h1>
        Ocurrió un <span className="error-formulario">problema</span> al pagar
        con Mercado Pago…
      </h1>
      <div className="acciones-checkout">
        <Boton onClick={() => navegar("Carrito")}>Volver al carrito</Boton>
        <Boton onClick={reintentar}>Reintentar</Boton>
        <Boton
          onClick={() =>
            navegar("CambioMetodoPagoCheckout", { id: idSeleccion })
          }
        >
          Cambiar método de pago
        </Boton>
      </div>
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
