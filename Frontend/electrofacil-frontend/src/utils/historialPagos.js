import { partesFechaPedido } from './fechaPedido.js';

//arreglo de metodos de pago
export const METODOS_PAGO = [
  ['mercadopago', 'En línea (Mercado Pago)'],
  ['mostrador', 'En mostrador (todos)'],
  ['efectivo', 'Efectivo en mostrador'],
  ['tarjeta', 'Tarjeta en mostrador'],
];

//devuelve el texto correspondiente o metodo no disponible si no existe
export function etiquetaMetodoPago(metodo) {
  return METODOS_PAGO.find(([valor]) => valor === metodo)?.[1] ?? 'Método no disponible';
}

//herramienta de filtro
export function filtrarHistorialPagos(pagos, fecha = '', metodo = '') {
  //dia de pago  
  return pagos.filter(p => {
    const fechaValida = p.fecha && !Number.isNaN(Date.parse(p.fecha)); //verifica fecha
    
    return (!fecha || (fechaValida && partesFechaPedido(p.fecha).fecha === fecha))
      && (!metodo || (metodo === 'mostrador' ? p.origen === 'fisico' : p.metodo === metodo));
  }).sort((a,b) => (Date.parse(b.fecha) || 0) - (Date.parse(a.fecha) || 0)
    || String(b.clave ?? b.id).localeCompare(String(a.clave ?? a.id), 'es', {numeric:true}));
}
