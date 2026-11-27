import test from 'node:test';
import assert from 'node:assert/strict';
import { crearPreferenciaWallet } from '../src/services/preferenciaWallet.js';

// El botón oficial recibe solo un ID; el backend sigue validando fecha, precios y stock.
test('Wallet crea la preferencia al enviar y conserva los datos originales del carrito', async () => {
  const datos={carrito_id:3, revision:'revision', fecha_programada:'2026-11-20T10:00:00-06:00', total:'14.35'};
  let llamadas=0;
  const confirmar=async solicitud=>{
    llamadas++;
    assert.deepEqual(solicitud,{...datos,metodo:'virtual',usar_wallet:true});
    return {id:'intento',preference_id:'preferencia',estado:'pendiente'};
  };
  assert.equal(llamadas,0);
  assert.equal(await crearPreferenciaWallet(confirmar,datos),'preferencia');
  assert.equal(llamadas,1);
});

test('Wallet no abre otro pago si el intento ya se resolvió o necesita revisión', async () => {
  for (const intento of [null,{estado:'pendiente'}, {preference_id:'pref',pedido_id:1},
    ...['cancelando','cancelado','revision'].map(estado=>({preference_id:'pref',estado}))]) {
    await assert.rejects(()=>crearPreferenciaWallet(async()=>intento,{}),/Consulta el estado/);
  }
});

test('Wallet conserva el error de la creación sin simular un pago exitoso', async()=>{
  await assert.rejects(()=>crearPreferenciaWallet(async()=>{throw new Error('El horario ya no está disponible');},{}),/horario/);
});
