import test from 'node:test';
import assert from 'node:assert/strict';
import { mensajesReembolsos } from '../src/utils/avisosReembolsos.js';

// La instantánea al reconectar recupera cada solicitud y no antepone las más nuevas.
test('recupera solicitudes ausentes con identidad estable y orden FIFO', () => {
  const dato = { tipo: 'resumen', hay_nuevos: true, avisos: [{ id: 9, reembolso_id: 18 }, { id: 7, reembolso_id: 15 }, { id: 8, reembolso_id: 16 }] };
  const avisos = mensajesReembolsos(dato, 7);
  assert.deepEqual(avisos.map(a => a.id), ['reembolso-evento:8', 'reembolso-evento:9']);
  assert.ok(avisos.every(a => a.grupo === 'reembolsos'));
  assert.match(avisos[0].texto, /#16/);
  assert.deepEqual(mensajesReembolsos(dato, 9), []);
});

test('lecturas sin pendientes y señales sin colección no inventan avisos', () => {
  assert.deepEqual(mensajesReembolsos({ hay_nuevos: false, avisos: [{ id: 1, reembolso_id: 3 }] }, 0), []);
  assert.deepEqual(mensajesReembolsos({ hay_nuevos: true }, 0), []);
});
