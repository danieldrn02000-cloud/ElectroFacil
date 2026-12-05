import test from 'node:test';
import assert from 'node:assert/strict';
import { compararPedidos } from '../src/utils/ordenPedidos.js';
import { formatearFechaPedido } from '../src/utils/fechaPedido.js';

test('prioriza pendientes de 11, 12 y 13; después finalizados de 14 y 10', () => {
  const datos = [
    { id:5, estado:'finalizado', fecha_programada:'2026-11-24T16:00:00Z' },
    { id:3, estado:'pendiente', fecha_programada:'2026-11-24T19:00:00Z' },
    { id:4, estado:'finalizado', fecha_programada:'2026-11-24T20:00:00Z' },
    { id:1, estado:'pendiente', fecha_programada:'2026-11-24T17:00:00Z' },
    { id:2, estado:'pendiente', fecha_programada:'2026-11-24T18:00:00Z' },
  ];
  assert.deepEqual([...datos].sort(compararPedidos).map((p)=>p.id),[1,2,3,4,5]);
  assert.deepEqual([...datos].sort((a,b)=>compararPedidos(a,b,false)).map((p)=>p.id),[4,3,2,1,5]);
});

test('fecha de creación para mostrador y desempates estables sin fechas inválidas', () => {
  const datos = [
    { id:3, estado:'pendiente' },
    { id:2, estado:'pendiente', fecha_programada:'2026-11-24T17:00:00Z' },
    { id:1, estado:'pendiente', fecha_programada:'2026-11-24T17:00:00Z' },
    { id:4, estado:'mostrador', creado_en:'2026-11-24T20:00:00Z' },
  ];
  assert.deepEqual([...datos].sort(compararPedidos).map((p)=>p.id),[1,2,3,4]);
});

test('formatea la fecha de cancelación con su día en la zona de la tienda', () => {
  const fecha = '2026-11-24T17:10:00Z';
  assert.match(formatearFechaPedido(fecha),/Mar\./);
  assert.doesNotMatch(formatearFechaPedido(fecha),/T17:10/);
});

test('agrupa pendientes y listos por fecha ascendente y los demás grupos por fecha descendente', () => {
  const datos = [
    {id:1,estado:'cancelado',creado_en:'2026-11-25T20:00:00Z'},
    {id:2,estado:'finalizado',creado_en:'2026-11-25T19:00:00Z'},
    {id:3,estado:'listo',creado_en:'2026-11-25T12:00:00Z'},
    {id:4,estado:'pendiente',creado_en:'2026-11-25T11:00:00Z'},
    {id:5,estado:'pendiente',creado_en:'2026-11-25T10:00:00Z'},
    {id:6,estado:'listo',creado_en:'2026-11-25T13:00:00Z'},
    {id:7,estado:'mostrador',creado_en:'2026-11-25T18:00:00Z'},
    {id:8,estado:'prorroga',creado_en:'2026-11-25T09:00:00Z'},
    {id:9,estado:'cancelado',creado_en:'2026-11-25T09:00:00Z'},
    {id:10,estado:'prorroga',creado_en:'2026-11-25T16:00:00Z'},
  ];
  assert.deepEqual([...datos].sort((a,b)=>compararPedidos(a,b)).map(p=>p.id),[5,4,3,6,10,8,1,9,2,7]);
  assert.deepEqual([...datos].sort((a,b)=>compararPedidos(a,b,false)).map(p=>p.id),[1,2,7,10,6,3,4,5,9,8]);
  assert.deepEqual(datos.filter(p=>p.estado==='pendiente').sort((a,b)=>compararPedidos(a,b,true,false)).map(p=>p.id),[5,4]);
  assert.deepEqual(datos.filter(p=>p.estado==='listo').sort((a,b)=>compararPedidos(a,b,true,false)).map(p=>p.id),[3,6]);
  assert.deepEqual(datos.filter(p=>p.estado==='prorroga').sort((a,b)=>compararPedidos(a,b,true,false)).map(p=>p.id),[10,8]);
});
