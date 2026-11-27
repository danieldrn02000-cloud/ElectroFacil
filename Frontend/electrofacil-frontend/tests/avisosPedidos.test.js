import test from 'node:test';
import assert from 'node:assert/strict';
import { mensajesPedidos } from '../src/utils/avisosPedidos.js';
import { avisoYaMostrado, guardarAvisoMostrado } from '../src/utils/avisosMostrados.js';

// Una reconexión debe recuperar cada cambio, agrupar altas y respetar el orden durable.
test('recupera cambios durante la ausencia sin adelantar los más recientes', () => {
  const dato = { tipo: 'resumen', hay_nuevos: true, hasta_evento: 15, avisos: [
    { id: 15, pedido_id: 105, tipo: 'reprogramado' },
    { id: 11, pedido_id: 101, tipo: 'nuevo' },
    { id: 13, pedido_id: 103, tipo: 'nuevo' },
    { id: 12, pedido_id: 102, tipo: 'cancelado' },
    { id: 10, pedido_id: 100, tipo: 'nuevo' },
  ] };
  const avisos = mensajesPedidos(dato, 10, false);
  assert.deepEqual(avisos.map((a) => a.texto), [
    'HAY NUEVOS PEDIDOS', 'Pedido 102 cancelado', 'Pedido 105 reprogramado',
  ]);
  assert.equal(new Set(avisos.map((a) => a.id)).size, avisos.length);
  assert.deepEqual(mensajesPedidos(dato, 15, false), []);
});

test('un evento en vivo recupera cambios intermedios sin perderlos', () => {
  const avisos = mensajesPedidos({ tipo: 'nuevo', hay_nuevos: true, hasta_evento: 24, avisos: [
    { id: 21, pedido_id: 101, tipo: 'nuevo' },
    { id: 22, pedido_id: 101, tipo: 'cancelado' },
    { id: 24, pedido_id: 103, tipo: 'nuevo' },
  ] }, 20, false);
  assert.deepEqual(avisos.map((a) => a.texto), [
    'HAY UN NUEVO PEDIDO', 'Pedido 101 cancelado', 'HAY UN NUEVO PEDIDO',
  ]);
});

test('los avisos del cliente permanecen separados de los del personal', () => {
  const dato = { hay_nuevos: true, hasta_evento: 8, avisos: [{ id: 8, pedido_id: 50, tipo: 'listo' }] };
  const avisos = mensajesPedidos(dato, 7, true);
  assert.equal(avisos.length, 1);
  assert.equal(avisos[0].texto, 'TU PEDIDO ESTA LISTO!');
  assert.equal(avisos[0].grupo, 'pedido-listo');
  assert.deepEqual(mensajesPedidos({ ...dato, hay_nuevos: false }, 7, true), []);
});

test('una cancelación es roja para cliente y personal y no se anuncia como listo', () => {
  const dato = {hay_nuevos:true, hasta_evento:9, avisos:[{id:9, pedido_id:51, tipo:'cancelado'}]};
  for (const cliente of [true,false]) {
    const [aviso]=mensajesPedidos(dato,8,cliente);
    assert.equal(aviso.tono,'peligro');
    assert.match(aviso.texto,/51.*cancelado/);
    assert.notEqual(aviso.grupo,'pedido-listo');
  }
});

test('una nueva carga omite los avisos mostrados y conserva los que seguían en cola', (t) => {
  const datos = new Map();
  const anterior = Object.getOwnPropertyDescriptor(globalThis, 'localStorage');
  Object.defineProperty(globalThis, 'localStorage', { configurable: true,
    value: { getItem: (clave) => datos.get(clave), setItem: (clave, valor) => datos.set(clave, valor) } });
  t.after(() => anterior ? Object.defineProperty(globalThis, 'localStorage', anterior) : Reflect.deleteProperty(globalThis, 'localStorage'));

  const resumen = { hay_nuevos: true, avisos: [
    { id: 1, tipo: 'cancelado', pedido_id: 21 }, { id: 2, tipo: 'listo', pedido_id: 22 },
  ] };
  const [cancelacion] = mensajesPedidos(resumen, 0, true);
  guardarAvisoMostrado('cliente:15', cancelacion);

  const alVolver = mensajesPedidos(resumen, 0, true);
  assert.deepEqual(alVolver.filter((aviso) => !avisoYaMostrado('cliente:15', aviso)).map((aviso) => aviso.id), ['cliente-listo:2']);
  assert.equal(avisoYaMostrado('cliente:16', alVolver[0]), false);

  const [grupo] = mensajesPedidos({ hay_nuevos: true, tipo: 'resumen', avisos: [
    { id: 13, tipo: 'nuevo' }, { id: 14, tipo: 'nuevo' },
  ] }, 0, false);
  guardarAvisoMostrado('trabajador:31', grupo);
  assert.ok(avisoYaMostrado('trabajador:31', { ...grupo, idsAgrupados: ['pedido-evento:14'] }));
  assert.equal(avisoYaMostrado('trabajador:31', { ...grupo, idsAgrupados: [...grupo.idsAgrupados, 'pedido-evento:15'] }), false);
});
