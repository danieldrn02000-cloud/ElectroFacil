import test from 'node:test';
import assert from 'node:assert/strict';
import { diagnosticoCheckout } from '../src/utils/diagnosticoCheckout.js';

test('el diagnóstico conserva códigos y referencia sin copiar errores o cuerpos completos',()=>{
  const dato=diagnosticoCheckout('consultar',{status:503,message:'token-secreto-qa',response:{payer:'persona@example.test'},
    diagnostico:{codigo:'MP_API_ERROR',referencia:'qa-123',http_status:401,mp_error:'unauthorized',causas:['2067'],
      detalle:'Bearer token-secreto-qa',token:'token-secreto-qa',payload:{card:'4111111111111111'}}});
  assert.equal(dato.codigo,'MP_API_ERROR');assert.equal(dato.referencia,'qa-123');assert.equal(dato.estadoProveedor,401);
  assert.equal(dato.detalle,undefined);assert.ok(!JSON.stringify(dato).includes('token-secreto-qa'));
  assert.ok(!JSON.stringify(dato).includes('persona@example.test'));
});
test('distingue una pérdida de conexión de una respuesta HTTP rechazada',()=>{
  assert.equal(diagnosticoCheckout('iniciar',new Error('red')).codigo,'CHECKOUT_NETWORK_ERROR');
  assert.equal(diagnosticoCheckout('consultar',{status:409}).codigo,'CHECKOUT_HTTP_ERROR');
});
