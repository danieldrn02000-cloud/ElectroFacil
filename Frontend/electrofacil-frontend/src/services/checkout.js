import { peticion } from './clienteHttp.js';
export const iniciarCheckout = (datos) => peticion('/checkout/iniciar', {method:'POST',body:JSON.stringify(datos)});
export const consultarCheckout = (id, signal) => peticion(`/checkout/${encodeURIComponent(id)}`,{signal});

export const reintentarCheckout = (id) => peticion(`/checkout/${encodeURIComponent(id)}/reintentar`,{method:'POST'});
