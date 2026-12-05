import test from 'node:test';
import assert from 'node:assert/strict';
import { conectarAvisos } from '../src/services/canalAvisos.js';

function preparar(t) {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const anterior = globalThis.WebSocket;
  const sockets = [];
  globalThis.WebSocket = class {
    constructor(url) { this.url = url; sockets.push(this); }
    close() { this.cerrado = true; }
    mensaje(dato) { this.onmessage({ data: JSON.stringify(dato) }); }
  };
  t.after(() => { globalThis.WebSocket = anterior; });
  return sockets;
}
async function resolver() { for (let i = 0; i < 8; i++) await Promise.resolve(); }

test('el resumen inicial usa solo WS y los latidos no consultan HTTP', async (t) => {
  const sockets = preparar(t), recibidos = [];
  const obtener = t.mock.fn(async () => ({ hasta_evento: 4 }));
  const cerrar = conectarAvisos('wss://ejemplo.test/ws', obtener, (d) => recibidos.push(d));
  t.after(cerrar);
  assert.equal(obtener.mock.callCount(), 0);
  sockets[0].mensaje({ tipo: 'resumen', hasta_evento: 5 });
  for (let i = 0; i < 5; i++) {
    sockets[0].mensaje({ tipo: 'latido' });
    t.mock.timers.tick(15000);
  }
  await resolver();
  assert.equal(obtener.mock.callCount(), 0);
  assert.equal(recibidos.length, 1);
});

test('si tarda el resumen recupera por HTTP y evita reemplazar un WS más reciente', async (t) => {
  const sockets = preparar(t), recibidos = [];
  let completar;
  const obtener = t.mock.fn(() => new Promise((resolve) => { completar = resolve; }));
  const cerrar = conectarAvisos('wss://ejemplo.test/ws', obtener, (d) => recibidos.push(d));
  t.after(cerrar);
  t.mock.timers.tick(5000);
  await resolver();
  assert.equal(obtener.mock.callCount(), 1);
  sockets[0].mensaje({ tipo: 'resumen', hasta_evento: 7 });
  completar({ hasta_evento: 6 });
  await resolver();
  assert.deepEqual(recibidos.map((d) => d.hasta_evento), [7]);
});

test('reconecta y recupera los cambios ocurridos durante la ausencia', async (t) => {
  const sockets = preparar(t), recibidos = [];
  const obtener = t.mock.fn(async () => ({ hasta_evento: 3 }));
  const cerrar = conectarAvisos('wss://ejemplo.test/ws', obtener, (d) => recibidos.push(d));
  t.after(cerrar);
  sockets[0].mensaje({ tipo: 'resumen', hasta_evento: 2 });
  sockets[0].onclose({ code: 1012 });
  await resolver();
  t.mock.timers.tick(1000);
  assert.equal(sockets.length, 2);
  sockets[1].mensaje({ tipo: 'resumen', hasta_evento: 8 });
  t.mock.timers.tick(5000);
  await resolver();
  assert.deepEqual(recibidos.map((d) => d.hasta_evento), [2, 3, 8]);
  assert.equal(obtener.mock.callCount(), 1);
});

test('un cierre por sesión inválida no dispara reintentos ni consultas', async (t) => {
  const sockets = preparar(t);
  const obtener = t.mock.fn();
  const cerrar = conectarAvisos('wss://ejemplo.test/ws', obtener, () => {});
  t.after(cerrar);
  sockets[0].onclose({ code: 1008 });
  t.mock.timers.tick(60000);
  await resolver();
  assert.equal(sockets.length, 1);
  assert.equal(obtener.mock.callCount(), 0);
});

test('la señal de stock no necesita cursor ni hace consultas de avisos', async (t) => {
  const sockets = preparar(t), recibidos = [];
  const obtener = t.mock.fn();
  const cerrar = conectarAvisos('wss://ejemplo.test/ws', obtener, (dato) => recibidos.push(dato));
  t.after(cerrar);
  const resumen = { tipo: 'resumen', hasta_evento: 4, sincronizar_stock: true };
  sockets[0].mensaje(resumen);
  sockets[0].mensaje({ tipo: 'stock' });
  sockets[0].mensaje({ tipo: 'latido' });
  t.mock.timers.tick(60000);
  await resolver();
  assert.deepEqual(recibidos, [resumen, { tipo: 'stock' }]);
  assert.equal(obtener.mock.callCount(), 0);
});

test('al cambiar de cuenta o salir se aborta el respaldo pendiente', async (t) => {
  const sockets = preparar(t), recibidos = [];
  let signal, completar;
  const cerrar = conectarAvisos('wss://ejemplo.test/ws', (s) => {
    signal = s;
    return new Promise((resolve) => { completar = resolve; });
  }, (d) => recibidos.push(d));
  t.mock.timers.tick(5000);
  await resolver();
  cerrar();
  assert.equal(signal.aborted, true);
  completar({ hasta_evento: 9 });
  await resolver();
  assert.equal(recibidos.length, 0);
  assert.equal(sockets[0].cerrado, true);
});
