import test from 'node:test';
import assert from 'node:assert/strict';
import { adaptarDatos } from '../src/adaptadores/datosInterfaz.js';

// Una solicitud física no depende de un pago virtual y conserva los datos de la compra original.
test('reembolso físico vincula únicamente la línea solicitada del pedido original', () => {
    const datos = adaptarDatos({
        pedidos: [{ id: 1, total: '48', estado_pedido: 'mostrador', metodo_pago: 'pago fisico con tarjeta' }],
        detalles: [
            { id: 4, orden_pedido_id: 1, producto_id: 10, nombre_producto: 'Nombre al comprar', precio_unitario: '12', cantidad: 2, sin_garantia: false },
            { id: 5, orden_pedido_id: 1, producto_id: 11, nombre_producto: 'Otro producto', precio_unitario: '24', cantidad: 1, sin_garantia: true },
        ],
        productos: [{ id: 10, nombre: 'Nombre actual', precio: '99', imagen_url: '/media/imagen.png' }],
        reembolsos: [{ id: 7, pedido_id: 1, detalle_pedido_id: 4, importe: '24', estado_solicitud: 'pendiente', metodo_devolucion: 'efectivo' }],
        categoriasSinGarantia: [{ id: 1, nombre: 'Excluida', categoria_id: 9 }],
    });
    const solicitud = datos.reembolsos[0];
    assert.equal(solicitud.pedido_id, 1);
    assert.equal(solicitud.total, 24);
    assert.equal(solicitud.metodo_devolucion, 'efectivo');
    assert.deepEqual(solicitud.detalles.map(d => d.id), [4]);
    assert.equal(solicitud.detalles[0].nombre, 'Nombre al comprar');
    assert.equal(solicitud.detalles[0].subtotal, 24);
    assert.equal(datos.pedidos[0].detalles[1].sin_garantia, true);
    assert.equal(datos.categoriasSinGarantia[0].nombre, 'Excluida');
});

test('solicitudes históricas sin línea individual no se atribuyen a todos los productos', () => {
    const { reembolsos } = adaptarDatos({
        pedidos: [{ id: 1, total: '24' }], pagos: [{ id: 10, pedido_id: 1, importe: '24' }],
        detalles: [{ id: 2, orden_pedido_id: 1, nombre_producto: 'Histórico', precio_unitario: '24', cantidad: 1 }],
        reembolsos: [{ id: 1, pago_id: 10, importe: '24', estado_solicitud: 'aprobado' }],
    });
    assert.equal(reembolsos[0].pedido_id, 1);
    assert.deepEqual(reembolsos[0].detalles, []);
});

test('pedido pagado y vencido habilita reembolso; cancelación voluntaria o impaga no', async () => {
    const {puedeSolicitarReembolso}=await import('../src/utils/reembolsosPedido.js');
    const pedido={estado:'cancelado',pago:'reembolso pendiente',entregado_en:null,
      cancelado_en:'2026-11-18T10:00:00-06:00',limite_prorroga:'2026-11-18T09:00:00-06:00',
      motivo_cancelacion:'Venció el límite de prórroga para recoger el pedido.'};
    assert.equal(puedeSolicitarReembolso(pedido),true);
    assert.equal(puedeSolicitarReembolso({...pedido,pago:'pendiente'}),false);
    assert.equal(puedeSolicitarReembolso({...pedido,motivo_cancelacion:'Cancelado por el cliente.'}),false);
    assert.equal(puedeSolicitarReembolso({...pedido,cancelado_en:'2026-11-18T08:00:00-06:00'}),false);
});
