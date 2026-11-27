import test from 'node:test';
import assert from 'node:assert/strict';
import { adaptarDatos } from '../src/adaptadores/datosInterfaz.js';
import { filtrarHistorialPagos, presentarEstadoPago } from '../src/utils/historialPagos.js';

const datos={
  pedidos:[{id:11,total:'10',estado_pedido:'finalizado'}, {id:12,total:'24',estado_pedido:'mostrador'}],
  pagos:[{id:1,pedido_id:11,importe:'10',status:'approved',creado_en:'2026-11-20T12:00:00Z',aprobado_en:'2026-11-21T02:30:00Z'}],
  pagosFisicos:[{id:1,pedido_id:12,importe:'24',status:'approved',metodo:'efectivo',aprobado_en:'2026-11-20T20:00:00Z'}],
  eventosPago:[{id:1,pago_id:1,status:'approved',registrado_en:'2026-11-21T02:30:00Z'}],
  reembolsos:[{id:7,pago_id:1,importe:'10',estado_solicitud:'pendiente'}],
};

test('combina pagos físicos y virtuales sin confundir IDs ni relaciones de eventos y reembolsos',()=>{
  const resultado=adaptarDatos(datos);
  assert.equal(resultado.pagos.length,2);
  assert.equal(new Set(resultado.pagos.map(p=>p.clave)).size,2);
  assert.equal(resultado.eventosPago[0].pedido_id,11);
  assert.equal(resultado.eventosPago[0].total,10);
  assert.equal(resultado.eventosPago[1].pedido_id,12);
  assert.equal(resultado.eventosPago[1].total,24);
  assert.equal(resultado.eventosPago[1].metodo,'efectivo');
  assert.equal(resultado.reembolsos[0].pedido_id,11);
});

test('el filtro usa el día de Ciudad de México que se muestra en la tarjeta',()=>{
  const {pagos}=adaptarDatos(datos);
  assert.equal(filtrarHistorialPagos(pagos,'2026-11-20').length,2);
  assert.equal(filtrarHistorialPagos(pagos,'2026-11-21').length,0);
});

test('combina fecha y método y permite agrupar efectivo y tarjeta como mostrador',()=>{
  const {pagos}=adaptarDatos({...datos,pagosFisicos:[...datos.pagosFisicos,
    {id:2,pedido_id:13,importe:'7',status:'approved',metodo:'tarjeta',aprobado_en:'2026-11-20T22:00:00Z'}]});
  assert.equal(filtrarHistorialPagos(pagos,'2026-11-20','mostrador').length,2);
  assert.equal(filtrarHistorialPagos(pagos,'2026-11-20','efectivo').length,1);
  assert.equal(filtrarHistorialPagos(pagos,'2026-11-20','tarjeta').length,1);
  assert.equal(filtrarHistorialPagos(pagos,'2026-11-20','mercadopago').length,1);
  assert.equal(filtrarHistorialPagos(pagos,'2026-11-19','efectivo').length,0);
});

test('ordena de más reciente a más antiguo sin modificar las colecciones originales',()=>{
  const {pagos}=adaptarDatos(datos);
  const original=pagos.map(p=>p.clave);
  assert.deepEqual(filtrarHistorialPagos(pagos).map(p=>p.clave),['virtual:1','fisico:1']);
  assert.deepEqual(pagos.map(p=>p.clave),original);
});

test('conserva los intentos pendientes o rechazados de Mercado Pago en los filtros',()=>{
  const {eventosPago}=adaptarDatos({eventosPago:[
    {id:8,intento_checkout_id:'intento',importe:'30',status:'pendiente',registrado_en:'2026-11-21T02:30:00Z'},
    {id:9,pago_id:3,importe:'30',status:'rejected',registrado_en:'2026-11-21T02:35:00Z'}]});
  const filtrados=filtrarHistorialPagos(eventosPago,'2026-11-20','mercadopago');
  assert.equal(filtrados.length,2);
  assert.equal(filtrados[0].estado,'rejected');
  assert.equal(filtrados[1].total,30);
  assert.equal(filtrados[1].pedido_id,undefined);
});

test('oculta la apertura del checkout y presenta los resultados del pago en español', () => {
  const { eventosPago } = adaptarDatos({ ...datos, eventosPago: [
    ...datos.eventosPago,
    { id: 2, accion: 'checkout_iniciado', status: 'pendiente' },
    { id: 3, accion: 'pago_rechazado', status: 'rejected' },
  ] });
  assert.deepEqual(eventosPago.map((p) => p.clave), ['evento:1', 'evento:3', 'evento-fisico:1']);
  assert.deepEqual(presentarEstadoPago(eventosPago[0].estado), ['Aprobado', 'exito']);
  assert.deepEqual(presentarEstadoPago(eventosPago[1].estado), ['Rechazado', 'peligro']);
  assert.deepEqual(presentarEstadoPago('in_process'), ['En proceso', 'espera']);
});
