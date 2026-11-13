import { useEffect, useState } from "react";
import {
  consultarCheckout,
  reintentarCheckout,
} from "../../services/checkout.js";
import Boton from "../../componentes/Boton.jsx";

// La URL de retorno solo identifica el intento: nunca acredita el pago.
//recibe id de seleccion y navegar
export default function ProcesandoPago({ idSeleccion, navegar }) {
  const [error, setError] = useState("");
  const [checkout, setCheckout] = useState(null);
  useEffect(() => {
    const controlador = new AbortController();
    let timer;

    async function consultar() {
      try {
        //resultado es la respuesta a consultar checkout con id seleccion 
        const resultado = await consultarCheckout(
          idSeleccion,
          controlador.signal,
        );
        //si se salio de la pagina regresar
        if (controlador.signal.aborted) return;
        
        setCheckout(resultado);
        setError("");
        //si hubo respuesta exitosa nos vamos a pedido realizado
        if (resultado.pedido_id) {
          navegar("PedidoRealizado", { id: resultado.pedido_id }, true);
          return;
        }
        //si no fue exitosa nos vamos a la pagina de fallo de pago
        if (resultado.estado === "fallido") {
          navegar("falloPago", { id: idSeleccion }, true);
          return;
        }
        //atrapamos errores del srevidor
      } catch (e) {
        if (controlador.signal.aborted) return;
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
  }, [idSeleccion, navegar]);
  
  return (
    <section className="resultado-checkout">
      <div className="espera-checkout" role="status">
        <span className="spinner-pago" aria-hidden="true" />
        <h1>
          Esperando el resultado de tu pago
          <br />
          Por favor espera un momento…
        </h1>
      </div>
      <p>
        Estamos comprobando el resultado con Mercado Pago. Salir de esta página no
        confirma ni cancela el cobro.
      </p>
      {checkout?.checkout_url && (
        <a
          href={checkout.checkout_url}
        >
          Abrir Mercado Pago
        </a>
      )}
      {error && (
        <p role="alert">{error} Se volverá a consultar el resultado.</p>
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
