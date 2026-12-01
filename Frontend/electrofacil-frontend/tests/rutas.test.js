import test from 'node:test';
import assert from 'node:assert/strict';
import { crearDireccion, leerRuta, resolverSeleccion, requiereSeleccion } from '../src/app/rutas.js';

// Los enlaces de administración deben sobrevivir una recarga sin guardar perfiles en el historial.
test('recupera un usuario por registro desde la fuente actual', () => {
    const usuario = { registro: 26345678, nombre: 'Ana' };
    const direccion = crearDireccion('DetalleUsuario', { id: usuario.registro });
    assert.equal(direccion.url, '/DetalleUsuario/26345678');
    globalThis.window = { location: { pathname: direccion.url, search: '' } };
    const ruta = leerRuta();
    assert.equal(requiereSeleccion(ruta.pagina), true);
    assert.equal(resolverSeleccion(ruta, { usuarios: [usuario] }), usuario);
    assert.equal(resolverSeleccion(ruta, { usuarios: [] }), null);
});

// Evita mostrar otro registro si el enlace de un pago apunta a un pedido ausente.
test('resuelve el pedido del enlace de pago por su identificador', () => {
    const pedido = { id: 12, total: 20 };
    globalThis.window = { location: { pathname: crearDireccion('DetallePedido', { id: 12 }).url, search: '' } };
    const ruta = leerRuta();
    assert.equal(resolverSeleccion(ruta, { pedidos: [{ id: 13 }, pedido] }), pedido);
    assert.equal(resolverSeleccion(ruta, { pedidos: [{ id: 13 }] }), null);
});

test('rechaza identificadores en los historiales y tolera enlaces mal codificados', () => {
    for (const pathname of ['/MisPagos/1', '/EventosPago/1', '/Notificaciones/1', '/DetalleUsuario/%E0%A4%A']) {
        globalThis.window = { location: { pathname, search: '' } };
        assert.equal(leerRuta().pagina, 'NoEncontrada');
    }
});

// Las páginas del flujo de reembolsos deben recuperar el pedido o la solicitud al recargar.
test('rutas de solicitudes resuelven su colección correcta y admiten enlaces directos', () => {
    const pedido = { id: 3 };
    const reembolso = { id: 8, pedido_id: 3 };
    for (const [pagina, dato] of [['solicitarReembolso', pedido], ['solicitudRealizada', reembolso], ['DetalleReembolso', reembolso]]) {
        globalThis.window = { location: { pathname: crearDireccion(pagina, dato).url, search: '' } };
        const ruta = leerRuta();
        assert.equal(requiereSeleccion(ruta.pagina), true);
        assert.equal(resolverSeleccion(ruta, { pedidos: [pedido], reembolsos: [reembolso] }), dato);
        assert.equal(resolverSeleccion(ruta, {}), null);
    }
    globalThis.window = { location: { pathname: '/CategoriasSinGarantia', search: '' } };
    assert.equal(leerRuta().pagina, 'CategoriasSinGarantia');
    assert.equal(requiereSeleccion(leerRuta().pagina), false);
});

test('la categoría de origen de un producto nuevo se conserva en la consulta sin identificar un producto', () => {
    const direccion = crearDireccion('AnadirProducto', { categoria_id: 8 });
    assert.equal(direccion.url, '/AnadirProducto?categoria=8');
    const url = new URL(direccion.url, 'https://electrofacil.test');
    globalThis.window = { location: url };
    const ruta = leerRuta();
    assert.equal(ruta.categoriaInicialId, '8');
    assert.equal(ruta.idSeleccion, null);
    assert.equal(resolverSeleccion(ruta, { productos: [{ id: 8 }] }), null);
    assert.equal(crearDireccion('AnadirProducto').url, '/AnadirProducto');
});

test('la ruta de edición conserva el identificador del producto y omite la categoría sugerida', () => {
    const producto = { id: 8, categoria_id: 4 };
    const direccion = crearDireccion('AnadirProducto', producto);
    assert.equal(direccion.url, '/AnadirProducto/8');
    globalThis.window = { location: new URL(`${direccion.url}?categoria=6`, 'https://electrofacil.test') };
    const ruta = leerRuta();
    assert.equal(ruta.categoriaInicialId, null);
    assert.equal(resolverSeleccion(ruta, { productos: [producto] }), producto);
});
