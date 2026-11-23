# Reembolsos: revisión por el personal

El personal puede aprobar o denegar solicitudes pendientes, consultar el pedido original y administrar las categorías sin garantía. Se reutilizan los campos de revisión y devolución de `reembolso`; el CRUD antiguo sigue siendo de solo lectura.

## Activación

Con el backend detenido y tu entorno virtual activo, desde `Backend`:

```bash
alembic upgrade head
```

La migración `e375fb0165bc` crea `avisos_reembolso` y `lecturas_avisos_reembolso`. También genera avisos para solicitudes que ya estaban pendientes. La revisión posterior `f486ac1276cd` separa aprobación y entrega con `codigo` y `finalizado`; consulta [Código y finalización](README-codigo-finalizacion-reembolso.md). No se ejecutaron sobre tu base durante el desarrollo.

No hay nuevas dependencias ni variables `.env`. Para el correo se reutilizan `RESEND_API_KEY` y `RESEND_FROM_EMAIL`; el remitente debe estar autorizado en Resend. Para avisos se reutilizan PostgreSQL LISTEN/NOTIFY, la conexión existente y los orígenes permitidos en `CORS_ORIGINS`. El frontend conserva el proxy `/api` y usa WebSockets del mismo origen.

## Revisión y dinero

- `/Reembolsos` ordena de más reciente a más antigua, con desempate por ID; muestra fecha/hora, producto histórico, usuario, importe y estado con color. Permite filtrar por fecha y estado y abrir las categorías sin garantía.
- `/DetalleReembolso/{id}` muestra el motivo original, estado, importe, medio y datos de revisión. Aceptar/denegar aparecen solo en solicitudes pendientes. Tiene navegación al pedido y a la lista de reembolsos.
- Denegar abre un diálogo con motivo obligatorio de 10–2000 caracteres. Se guarda el texto normalizado en `observacion_revision`, junto al registro del revisor y `revisado_en`; el cliente también puede leerlo.
- Para **efectivo**, aprobar genera un código de seis dígitos y encola el correo para que el cliente pase a mostrador. El personal registra la entrega después, escribiendo ese código y pulsando **Finalizar reembolso**; solo entonces se guardan `finalizado=true` y `reembolsado_en`. El sistema registra una entrega manual; no mueve dinero por sí mismo.
- Si el pago original fue **en línea**, también se devuelve en efectivo. La aprobación genera el código y el correo de cobro; el personal puede finalizar con el mismo formulario. No se llama a Mercado Pago para devolver dinero.
- No se cambia el stock al decidir: un artículo defectuoso devuelto no se pone automáticamente a la venta.
- La decisión es definitiva. Repetir la misma operación devuelve el resultado existente, sin volver a registrar efectivo ni crear otro correo. Una solicitud cancelada, aprobada o denegada no puede convertirse en una decisión distinta.

Los permisos se comprueban en el caso de uso y de nuevo con el rol vigente en base de datos. El revisor y las fechas proceden del servidor. El formulario no acepta importe ni una identidad de revisor proporcionados por el navegador. El bloqueo `pedido → solicitud` coincide con el de la cancelación del cliente para resolver operaciones concurrentes.

## Categorías sin garantía

El personal abre `/CategoriasSinGarantia`, pulsa **Añadir nueva categoría** y selecciona una categoría activa del catálogo. No se ofrecen las ya excluidas. El servidor obtiene su nombre; las altas repetidas no duplican la exclusión. **Eliminar** retira únicamente la exclusión, conservando la categoría y las solicitudes anteriores.

La validación al crear solicitudes y la edición de exclusiones comparten el bloqueo de categoría para evitar comprobar una configuración mientras se modifica. Añadir una exclusión no deniega retroactivamente solicitudes ya creadas.

## Correos

La decisión y una fila de `notificaciones` de tipo `reembolso_decision` se confirman en la misma transacción. El contenido incluye el ID de solicitud/pedido, la decisión y, según corresponda, el motivo de rechazo, el código e instrucciones para cobrar en mostrador.

El proceso de correos espera señales o la próxima fecha persistida y reintenta hasta cinco veces, sin consultar la cola cada 60 segundos. Los reintentos conservan la misma clave de idempotencia de Resend. Un fallo del proveedor no revierte la decisión ni vuelve a entregar efectivo. El resultado se conserva como `pendiente`, `fallido` o `enviado`, con intentos y fechas en `notificaciones`. Los logs identifican notificación, intento y clase de error sin imprimir el destinatario o el motivo.

## Avisos en tiempo real y al regresar

Crear una solicitud guarda su aviso durable en la misma transacción y publica una señal PostgreSQL. La señal despierta el WebSocket `/reembolsos-personal/avisos/ws`. El personal ve **HAY UNA NUEVA SOLICITUD DE REEMBOLSO #ID**. Si estaba desconectado, la lectura HTTP y la instantánea inicial del socket recuperan lo pendiente.

El cursor es individual y está separado del de pedidos. Abrir Reembolsos desde la navegación reconoce hasta el último aviso recibido; no consume solicitudes posteriores. Cerrar la X solo retira la banda visual. Los avisos comparten la cola existente: se muestra uno a la vez y los más recientes se añaden al final.

Una señal de creación, decisión, cancelación o cambio de categorías refresca las pantallas del módulo en segundo plano. Los botones esperan la respuesta y la actualización de datos, sin recargar el documento. Los sockets de pedidos y de reembolsos filtran sus recursos para no intercambiar cursores ni avisos.

## Validación

Se comprobaron reglas, permisos, idempotencia, rechazo, finalización del efectivo mediante código, aprobación de un pago en línea con devolución en efectivo, rollback, exclusiones, cursores y reintentos de correo con datos ficticios. El transporte WebSocket comprueba el aislamiento entre módulos. Las pruebas de repositorios utilizan SQLite y no simulan los bloqueos de PostgreSQL.

```bash
# Backend, con entorno virtual activo
DATABASE_URL=sqlite:// python -m unittest discover -s tests

# Frontend/electrofacil-frontend
npm run lint
node --test --test-isolation=none tests/*.test.js
npm run build
```

Se validó el SQL de la migración para PostgreSQL sin aplicarlo. También se probó la aplicación real en Chromium con API/WebSockets simulados: revisión, actualización de la lista por nueva solicitud, cola visual, recuperación de avisos al regresar, recarga, filtros, categorías y tamaños móvil/escritorio. El encolado y envío de correo se verificaron en las pruebas del backend con un proveedor ficticio. No se enviaron correos reales ni se ejecutaron reembolsos de prueba con dinero.

La revisión `f7b329d016ef` actualiza las solicitudes en línea todavía no ejecutadas. También permite revisar y finalizar devoluciones de pedidos pagados cancelados por vencimiento de prórroga, conservando la verificación de propietario, importe y código.
