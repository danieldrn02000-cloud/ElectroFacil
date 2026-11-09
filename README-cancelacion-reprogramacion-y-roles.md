# Cancelación, reprogramación, cambio de rol y cola de avisos

## Cliente

Los detalles del pedido incluyen **Reprogramar pedido**, **Cambiar método de pago** y **Cancelar pedido**. Cancelar abre un diálogo con Regresar, cierre mediante Escape y confirmación explícita. No se puede cancelar un pedido entregado. La API verifica la cuenta activa y la propiedad del pedido; nunca toma la identidad desde el formulario.

Cancelar cambia el pedido a cancelado, invalida QR y código, libera la reserva y el cupo de recolección y registra historial y movimiento de inventario. No aumenta el stock físico: las unidades reservadas todavía estaban en tienda. Disminuye el reservado y se recalcula `disponible = físico - reservado`. La referencia manual no cambia. Repetir la solicitud no duplica la liberación. Si el pago estaba finalizado, queda **reembolso pendiente**, sin realizar una devolución ni modificar PagoVirtual.

**Reprogramacion** reutiliza la agenda del carrito: lunes a viernes, franjas de diez minutos de 08:00 a 16:50, más de diez minutos de anticipación, hasta catorce días y máximo cinco pedidos por franja. Se permite una sola reprogramación por pedido, pendiente o listo, antes del límite final de recolección. No se permite durante prórroga. Debe elegirse una franja diferente.

Al confirmar se reserva el nuevo cupo y se libera el anterior dentro de una transacción. Se conserva inventario reservado, precios, pago, QR y código. El pedido vuelve a pendiente y **todos los productos vuelven a necesitar preparación**. Se limpian `listo_en`, `limite_retiro` y `limite_prorroga`; los plazos de 24/48 horas se calculan nuevamente al marcarlo listo, conforme al flujo existente. El código no sirve para entregar mientras esté pendiente. Al prepararlo otra vez se genera un nuevo aviso de listo para el cliente.

**CambioMetodoPago** muestra el método actual y el botón de cambio deshabilitado. Es una interfaz informativa: no cambia pagos ni habilita pagos en línea.

## Administrador

En DetalleUsuario, **Cambiar rol** despliega cliente, trabajador y administrador. Al seleccionar otro rol se guarda y se revocan las sesiones del usuario para que vuelva a entrar con sus permisos nuevos. También se invalidan altas de usuarios pendientes iniciadas por esa cuenta. No se envía correo. Seleccionar el rol actual no cierra sesiones.

Si un administrador cambia su propio rol, sale de la sesión y vuelve al inicio de sesión. Se impide degradar al último administrador activo. La validación de autorización se repite bajo bloqueo en el repositorio.

## Avisos y actualización en tiempo real

Se conservan PostgreSQL LISTEN/NOTIFY y los WebSockets de FastAPI. Cancelar y reprogramar crean avisos durables con **Pedido {id} cancelado** y **Pedido {id} reprogramado**. El aviso y el cambio confirman juntos: un rollback no publica cambios. Las cancelaciones automáticas también avisan al personal. Las pantallas abiertas se actualizan conservando la vista.

Se muestra una sola banda flotante para los avisos de operaciones y los de pedidos. Los mensajes se agregan al final; cerrar con X muestra el siguiente. Abrir PEDIDOS reconoce la lectura y quita el resaltado, pero no descarta los mensajes pendientes de la cola visual. Al volver al sitio se recuperan los avisos no leídos en orden; las altas de nuevos pedidos se agrupan en **HAY NUEVOS PEDIDOS**, mientras cancelaciones y reprogramaciones conservan su ID. La cola visual se separa por cuenta y rol.

## Migración y ejecución

No se añadieron dependencias ni variables de entorno. Con el entorno virtual activo, desde `Backend`, sobre una base gestionada por Alembic:

```powershell
alembic upgrade head
```

La revisión **f29c01ad673e**, posterior a **e17c52a940bd**, añade `ordenes_pedido.reprogramado_en` y el tipo de aviso. Conserva IDs y cursores de lectura. Permite un aviso por pedido y tipo para el personal y varias notificaciones de listo por pedido para el cliente. El downgrade se detiene si perdería reprogramaciones o avisos que el esquema anterior no puede representar.

No se modificó `.env` ni se migró la base externa. Se comprobó upgrade/downgrade/upgrade con registros anteriores en PostgreSQL aislado.

## Validación

Se probaron API, base de datos y WebSockets reales: permisos, propiedad, revocación de sesiones, último administrador, cancelación repetida y concurrente, stock físico constante, recuperación de reserva/cupo, pago pendiente de reembolso, reprogramación única y repetida, preparación por segunda vez, cupo lleno, competencia por el último lugar, intercambio de franjas y rollback ante reservas inconsistentes.

Chromium comprobó menú de roles, páginas nuevas, confirmación de cancelación, Escape/Regresar sin cambios, reprogramación, eventos en vivo, cola FIFO con una sola banda, cierre de sesión al cambiar el rol propio y vistas de 390/768/1280 px sin desbordamiento ni errores JavaScript. También se ejecutaron lint, build y pruebas de Python y Node.

Pruebas de regresión locales:

```powershell
# Desde Backend
python -m unittest discover -s tests -v
# Desde Frontend/electrofacil-frontend
node --test tests/*.test.js
npm run lint
npm run build
```
