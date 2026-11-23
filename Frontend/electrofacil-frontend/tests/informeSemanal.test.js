import test from 'node:test';
import assert from 'node:assert/strict';
import { escalaHorizontal, hoyMexico, lunesSemana, sumarDias, textoVariacion, monedaInforme } from '../src/utils/informeSemanal.js';

test('la fecha inicial usa México y el lunes, incluso al cambiar de año', () => {
  assert.equal(hoyMexico(new Date('2026-11-23T03:00:00Z')), '2026-11-22');
  assert.equal(lunesSemana('2026-11-22'), '2026-11-16');
  assert.equal(lunesSemana('2026-01-01'), '2025-12-29');
  assert.equal(sumarDias('2025-12-29', 6), '2026-01-04');
});

test('rechaza fechas vacías o inexistentes sin enviar filtros incorrectos', () => {
  for (const fecha of ['', '2026-02-30', 'sin-fecha']) assert.equal(lunesSemana(fecha), '');
});

test('escala con cero, valores grandes y una lista creciente de categorías', () => {
  for (const valores of [[0, 0], [1, 2, null], [1000, 800, 200], Array.from({ length: 2000 }, (_, i) => i)]) {
    const { limite, marcas } = escalaHorizontal(valores);
    assert.ok(limite >= Math.max(...valores));
    assert.equal(marcas[0], 0);
    assert.equal(marcas.at(-1), limite);
    assert.ok(marcas.every(Number.isInteger));
    assert.ok(marcas.length <= 6);
  }
});

test('explica aumentos, disminuciones y ausencia de una base comparable', () => {
  assert.match(textoVariacion(25), /aumento del 25%/);
  assert.match(textoVariacion(-50), /disminución del 50%/);
  assert.match(textoVariacion(0), /Sin cambio/);
  assert.match(textoVariacion(null), /no hay una base/);
  assert.match(monedaInforme('5.00'), /5\.00/);
});
