import test from 'node:test';
import assert from 'node:assert/strict';
import { esFalloTemporalCheckout } from '../src/utils/reintentoCheckout.js';
import { diagnosticoCheckout } from '../src/utils/diagnosticoCheckout.js';

test('la clasificación explícita impide repetir errores permanentes incluso con un 5xx',()=>{
  assert.equal(esFalloTemporalCheckout({status:502,diagnostico:{reintentable:false}}),false);
  assert.equal(esFalloTemporalCheckout({status:502,diagnostico:{reintentable:true}}),true);
  assert.equal(esFalloTemporalCheckout({status:409}),false);
  assert.equal(esFalloTemporalCheckout({status:500}),false);
  assert.equal(esFalloTemporalCheckout({status:429}),true);
  assert.equal(esFalloTemporalCheckout({}),true);
});
test('la consola muestra live_mode esperado y recibido sin copiar campos ajenos',()=>{
  const datos=diagnosticoCheckout('consultar',{status:409,diagnostico:{reintentable:false,diferencias:[
    {campo:'live_mode',codigo:'MP_LIVE_MODE_MISMATCH',esperado:false,recibido:true,token:'secreto'},
    {campo:'collector_id',codigo:'MP_COLLECTOR_MISMATCH',esperado:'123',recibido:'456'},
    {campo:'tarjeta',esperado:'secreto',recibido:'secreto'}]}});
  assert.equal(datos.diferencias.length,2);assert.equal(datos.diferencias[0].recibido,true);
  assert.equal(datos.reintentable,false);assert.ok(!JSON.stringify(datos).includes('secreto'));
});
