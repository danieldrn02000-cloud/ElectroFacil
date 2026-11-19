# Código y finalización de reembolsos

La aprobación y la devolución efectiva del dinero son etapas diferentes. Se añaden dos columnas a `reembolso`: `finalizado` (booleano no nulo, inicialmente falso) y `codigo` (texto de seis dígitos, inicialmente nulo).

## Activación

Desde `Backend`, con tu entorno virtual activo y el servidor detenido:

```bash
alembic upgrade head
```

La revisión nueva es `f486ac1276cd`, posterior a `e375fb0165bc`. No añade dependencias ni variables `.env`. Los correos siguen usando la configuración de Resend existente.

La migración conserva como finalizados los reembolsos aprobados que ya tenían `reembolsado_en` o el estado histórico `completado`; no inventa fechas ni vuelve a habilitar su cobro. Las aprobaciones antiguas que todavía no registraban una devolución reciben un código para poder continuar el flujo. Los códigos nuevos se generan al aprobar con `secrets.randbelow`, conservando ceros iniciales, por ejemplo `000007`.

## Flujo

1. El cliente crea una solicitud: `pendiente`, `finalizado=false` y sin código.
2. El personal aprueba. El servidor consulta el método de pago del pedido original y genera el código una sola vez. `estado_solicitud` pasa a `aprobado`, pero `finalizado` permanece falso y no se registra `reembolsado_en`.
3. Tanto si el pago fue en mostrador como si fue en línea, se encola el correo con el importe, instrucciones para pasar a mostrador y el código de seis dígitos. El cliente y el personal ven el mismo código en el detalle; solo su propietario y el personal pueden consultar esa solicitud.
4. Después de entregar el efectivo, el personal escribe el código y pulsa **Finalizar reembolso**. Se verifican permisos, aprobación, devolución en efectivo y código de esa solicitud. Entonces se guarda `finalizado=true` y la fecha `reembolsado_en`.
5. El formulario desaparece y ambas interfaces indican **Devolución: Finalizada**. El estado de solicitud continúa `aprobado`: `finalizado` es una columna separada.

Todos los reembolsos nuevos, incluidos los de pagos virtuales, se finalizan entregando efectivo y validando el código. La revisión `f7b329d016ef` convierte las solicitudes en línea todavía no ejecutadas; no modifica devoluciones históricas ya registradas ni llama a Mercado Pago.

Denegar conserva el motivo y el correo de rechazo, sin crear un código ni registrar una devolución.

## API y reintentos

- `POST /reembolsos-personal/{id}/decision`: recibe `decision` y `motivo`. Ya no acepta `efectivo_entregado`; aprobar no entrega dinero.
- `POST /reembolsos-personal/{id}/finalizar`: recibe únicamente `{"codigo":"000007"}`. El navegador no puede enviar importe, fecha, revisor o el valor de `finalizado`.
- Los permisos del personal se comprueban también contra el usuario vigente en base de datos. El bloqueo sigue el orden `pedido → reembolso` para serializar decisiones, cancelaciones y finalizaciones concurrentes.
- Un código incorrecto no modifica la solicitud. Una solicitud pendiente, denegada o cancelada no puede finalizarse.
- Repetir una aprobación conserva su código, revisión y único correo. Repetir una finalización correcta devuelve el resultado existente sin cambiar la fecha ni registrar otra entrega.
- El código se conserva para consulta después de finalizar; repetirlo no autoriza una segunda entrega. No es único global: se verifica junto al ID de solicitud y los permisos.
- El envío/reintento del correo conserva el texto con el código original. No se envía un segundo correo de aprobación al finalizar.

El botón espera la escritura y la actualización de datos, con indicador de carga. Los errores de código se muestran junto al formulario; no se recarga el documento ni se pierde la vista completa.

## Validación

Se verificaron generación y ceros iniciales, aprobación sin entregar efectivo, método de pago original, correo con código, permisos, acceso del propietario, códigos incorrectos, finalización idempotente, rollback, registros históricos y finalización en efectivo de pagos originales en línea. Las pruebas de repositorios usan SQLite y no simulan bloqueos de PostgreSQL.

Se generó y revisó el SQL de migración para PostgreSQL sin aplicarlo a tu base. En Chromium se probó la aplicación real con API/WebSockets simulados: código compartido, aprobación, error de código, finalización, recarga, estados históricos, línea pendiente y tamaños móvil/escritorio. No se enviaron correos reales ni se ejecutaron devoluciones con dinero durante las pruebas.
