import { useEffect, useState } from 'react';
import { consultarCheckout, reintentarCheckout } from '../../services/checkout.js';
import Boton from '../../componentes/Boton.jsx';

// La URL de retorno solo identifica el intento: nunca acredita el pago.
export default function ProcesandoPago({ idSeleccion, navegar }) {
  const [error,setError]=useState(''); const [checkout,setCheckout]=useState(null);
  useEffect(()=>{
    const controlador=new AbortController();let timer;
    async function consultar(){
      try {
        const resultado=await consultarCheckout(idSeleccion,controlador.signal);
        if(controlador.signal.aborted)return;
        setCheckout(resultado);setError('');
        if(resultado.pedido_id){navegar('PedidoRealizado',{id:resultado.pedido_id},true);return;}
        if(resultado.estado==='fallido'){navegar('falloPago',{id:idSeleccion},true);return;}
      }catch(e){if(controlador.signal.aborted)return;setError(e.message);}
      timer=setTimeout(consultar,5000);
    }
    consultar();return()=>{controlador.abort();clearTimeout(timer);};
  },[idSeleccion,navegar]);
  return <section className="resultado-checkout"><div className="espera-checkout" role="status"><span className="spinner-pago" aria-hidden="true"/><h1>Esperando el resultado de tu pago<br/>Por favor espera un momento…</h1></div>
    <p>Completa el pago en la pestaña de Mercado Pago. Cerrar esa pestaña no confirma ni cancela el cobro.</p>
    {checkout?.checkout_url && <a href={checkout.checkout_url} target="_blank" rel="noopener noreferrer">Abrir Mercado Pago</a>}
    {error && <p role="alert">{error} Se volverá a consultar el resultado.</p>}
  </section>;
}
export function FalloPago({idSeleccion,navegar}){
  const [error,setError]=useState('');
  async function reintentar(){
    const pestaña=window.open('about:blank','_blank');if(pestaña)pestaña.opener=null;
    try{const intento=await reintentarCheckout(idSeleccion);if(intento.pedido_id){pestaña?.close();navegar('PedidoRealizado',{id:intento.pedido_id});return;}
      if(!pestaña)throw new Error('Permite ventanas emergentes para abrir Mercado Pago.');
      pestaña.location.href=intento.checkout_url;
      navegar('ProcesandoPago',{id:idSeleccion});
    }catch(e){pestaña?.close();setError(e.message);}
  }
  return <section className="resultado-checkout"><h1>Ocurrió un <span className="error-formulario">problema</span> al pagar con Mercado Pago…</h1><div className="acciones-checkout">
    <Boton onClick={()=>navegar('Carrito')}>Volver al carrito</Boton><Boton onClick={reintentar}>Reintentar</Boton><Boton onClick={()=>navegar('CambioMetodoPagoCheckout',{id:idSeleccion})}>Cambiar método de pago</Boton></div>{error&&<p role="alert">{error}</p>}</section>;
}
