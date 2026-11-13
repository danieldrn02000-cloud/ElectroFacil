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
        Completa el pago en la pestaña de Mercado Pago. Cerrar esa pestaña no
        confirma ni cancela el cobro.
      </p>
      {checkout?.checkout_url && (
        <a
          href={checkout.checkout_url}
          target="_blank"
          rel="noopener noreferrer"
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
  
  //funcion para reintentar, nos vamos a otra pestaña
  async function reintentar() {
    const pestaña = window.open("about:blank", "_blank");
    if (pestaña) pestaña.opener = null;
    
    try {
      //obtenemos intento de reintentar checkout, le mandamos idSeleccion
      const intento = await reintentarCheckout(idSeleccion);
    
      //si obtenemos respuesta exitosa y pedido_id existe, cerramos la pestaña y nos vamos a pedido Realizado #id
      if (intento.pedido_id) {
        pestaña?.close();
        navegar("PedidoRealizado", { id: intento.pedido_id });
        return;
      }
      //si no puede abrir la pestaña, solicita abrirlas
      if (!pestaña)
        throw new Error("Permite ventanas emergentes para abrir Mercado Pago.");
      
      //nos vamos a intento.checkout_url
      pestaña.location.href = intento.checkout_url;
      navegar("ProcesandoPago", { id: idSeleccion });
    } catch (e) {
      pestaña?.close();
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
