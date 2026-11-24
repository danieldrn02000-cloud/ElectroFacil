# Correos y presentación de pedidos

## Correcciones de correo

Se revisó la versión integrada después de las fusiones. Se corrigieron dos debilidades reproducibles:

1. El arranque del correo esperaba que la conexión LISTEN quedara lista. Si esa conexión no llegaba a establecerse, tampoco se recuperaban correos ya guardados. Ahora el outbox se recupera al arrancar y los commits locales lo despiertan mediante una señal segura entre hilos. PostgreSQL LISTEN sigue sincronizando instancias y recuperando cambios tras reconectar.
2. El recordatorio comparaba la clave construida con `listo_en.isoformat()`. Un mismo instante se representa con textos distintos en UTC y Ciudad de México; eso podía marcar el aviso como fuera de vigencia. Se comparan instantes UTC y se conservan las claves anteriores para la idempotencia. Las fases que ya se enviaron no se vuelven a enviar con otra representación horaria.

No se añade un sondeo periódico para resolver estos casos. Una cola vacía sigue esperando una señal; los reintentos y recordatorios futuros siguen sus fechas persistidas. Una transacción revertida no publica una señal local ni envía correo.

Al crear un pedido web para pagar en mostrador se encola una confirmación de creación, con importe y programación. Esa confirmación faltaba en el flujo anterior. No se envía antes de confirmar la transacción. Los pagos en línea conservan su correo de aprobación; no reciben una segunda confirmación de creación. Los avisos de pedido listo, recordatorios y decisiones de reembolso se mantienen.

El adaptador Resend exige un ID de aceptación antes de dar el envío por confirmado. Si faltan variables o el proveedor rechaza el correo, los logs permiten distinguir:

| Diagnóstico | Revisar |
| --- | --- |
| `CORREO_CONFIGURACION_INCOMPLETA` | Presencia de `RESEND_API_KEY` y `RESEND_FROM_EMAIL` en el backend. |
| `RESEND_HTTP_401` / `RESEND_HTTP_403` | Credencial, permisos y remitente/dominio autorizado en Resend; el log incluye el tipo de error del SDK. |
| `RESEND_HTTP_429` | Límites del proveedor. |
| `RESEND_CONEXION` | Conexión con Resend o un error del cliente sin estado HTTP. |
| `RESEND_RESPUESTA_INVALIDA` | El SDK no devolvió una confirmación con ID. |

No se imprimen la clave privada, los destinatarios, los códigos ni el cuerpo de los mensajes. La aceptación por Resend no garantiza por sí sola la entrega a la bandeja: para un problema posterior, revisar el evento de entrega/rebote en Resend. Las pruebas del repositorio usan un proveedor simulado; no envían correos reales.

## Código destacado

Los correos de verificación/recuperación de cuenta y los códigos de reembolso incluyen HTML con el código a **36 px y en negritas**, manteniendo ceros iniciales. También conservan texto plano alternativo. Los valores y motivos se escapan antes de incorporarlos al HTML. Las claves de idempotencia no cambian.

## Pedidos y detalle

- `/Pedidos` abre sin ocultar estados: los pendientes van primero, por programación ascendente; después los demás, por programación descendente. Si no hay programación, se usa creación. Los empates tienen orden estable por ID.
- Se conservan los filtros. La vista compartida de Mis pedidos del cliente conserva su orden cronológico descendente.
- Cancelaciones y finalizaciones muestran su fecha real a la derecha de la programación, usando el formato con día de semana y hora de Ciudad de México.
- En el detalle siempre se muestra el método elegido. Se oculta solo «Pago pendiente» cuando el pedido está cancelado. El motivo de cancelación se muestra aunque no haya un pago.
- El aviso de prórroga pagada exige el motivo de vencimiento, el límite y la fecha de cancelación correspondientes; cancelar voluntariamente con un pago no se presenta como vencimiento.
- El botón pequeño de información abre un diálogo con explicación de fechas, días hábiles, recolección, cancelación, reprogramación, pago y reembolso. Se cierra con Escape, X o Entendido y devuelve el foco al botón que lo abrió.

## Aplicación

Desde `Backend`, con el entorno virtual activo, antes de reiniciar el backend actualizado:

```bash
alembic upgrade head
```

La migración `fb410d6e9a72`, posterior a `fa30d61529e4`, añade el nuevo tipo a la señal de correo. También recupera avisos marcados fuera de vigencia que nunca se intentaron enviar, únicamente si pertenecen al ciclo vigente y a la fase que corresponde ahora. No recupera avisos obsoletos ni reinicia fallos reales del proveedor que agotaron intentos.

No cambia credenciales ni requiere bibliotecas nuevas. La base de datos del usuario no se modifica desde las pruebas.
