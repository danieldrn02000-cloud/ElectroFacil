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
