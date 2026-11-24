# Próxima ejecución de correos y vencimientos

## Instalación

Con el entorno virtual activado, desde `Backend`, antes de arrancar la versión actualizada:

```bash
alembic upgrade head
```

La migración `f92b14c607de`, posterior a `f8d20a731b46`, agrega:

| Tabla | Campo | Uso |
| --- | --- | --- |
| `ordenes_pedido` | `proximo_recordatorio_en` | Próximo aviso de esa preparación del pedido. |
| `ordenes_pedido` | `proximo_vencimiento_en` | Próxima revisión de retiro/prórroga, redondeada hacia arriba a una franja de diez minutos. |
| `notificaciones` | `proximo_intento_en` | Próximo envío o reintento del correo pendiente. |

Incluye índices, recuperación de pedidos existentes y triggers transaccionales. No basta con crear las columnas manualmente. No hay nuevas dependencias ni variables de producción. Se conserva la configuración de Resend y la conexión LISTEN existente a la misma base de datos.

## Espera y recuperación

FastAPI espera la fecha más cercana con `asyncio`. Si no hay tareas, espera una señal de PostgreSQL; no consulta periódicamente una agenda vacía. Una nueva tarea o un cambio de fecha interrumpe la espera y se vuelve a calcular el próximo destino. La espera no conserva una transacción ni una conexión del pool ocupada; LISTEN sigue usando su conexión dedicada.

Las agendas de cancelaciones y vencimientos esperan LISTEN antes de recuperar las fechas persistidas. El correo se recupera al arrancar aunque LISTEN todavía no esté conectado: las confirmaciones locales lo despiertan después del commit. Al reconectar LISTEN se recuperan también cambios ocurridos durante el corte. Véase [correos y pedidos](README-correos-y-orden-pedidos.md). No se necesitan clientes ni WebSockets abiertos para enviar correos o procesar vencimientos. El backend debe mantenerse ejecutándose: estas tareas no pueden actuar mientras el alojamiento está suspendido.

## Correos

Marcar listo guarda el primer correo y calcula el siguiente recordatorio dentro de la misma transacción. Se conservan los avisos vigentes: pedido listo, una hora después, prórroga desde el límite real de retiro y advertencia dos horas antes del límite final. Se mantienen los días hábiles y los textos con las fechas reales.

Solo se consultan los pedidos cuyo próximo recordatorio ya corresponde. Al encolar el aviso se guarda su siguiente fecha. Después de una caída se recupera únicamente el recordatorio vigente más reciente; los anteriores no se envían acumulados. La clave por pedido/preparación/tipo y la idempotencia de Resend evitan duplicados.

Los reintentos de pedidos, confirmaciones de pago y decisiones de reembolso también quedan programados: esperan 1, 2, 4 y 8 minutos tras cada fallo, hasta un máximo de cinco intentos de envío. Al terminar o agotar intentos se quita la próxima fecha. Los errores de infraestructura provocan una recuperación en 30 segundos, sin interpretar un fallo SQL como una agenda vacía.

Cancelar, entregar o reprogramar limpia la fecha del pedido e invalida correos pendientes de la preparación anterior. Una nueva preparación tiene una secuencia distinta. El emisor y los triggers mantienen el orden de bloqueo pedido → notificación; si una operación falla, su rollback conserva las tareas y no publica señales.

## Franjas de vencimiento

Los vencimientos se aplican en minutos múltiplos de diez: `hh:00`, `hh:10`, `hh:20`, `hh:30`, `hh:40` y `hh:50`, usando Ciudad de México.

- Límite 11:03 → revisión 11:10; límite 11:10:00 → revisión 11:10.
- Arranque 11:03 → recuperación inmediata con corte lógico 11:00.
- Reanudación 11:13 con trabajo atrasado → próxima revisión 11:20.
- Al pasar a prórroga se guarda la franja del límite final. Al cancelar o entregar se elimina la fecha.
- Sin vencimientos programados no se consulta la base cada diez minutos. Las revisiones con trabajo siguen respetando esas franjas; una señal a las 11:03 no adelanta una cancelación a esa hora.

Crear, preparar, reprogramar y cancelar recalculan la planificación mediante triggers, incluso si el cambio procede de otra instancia del backend. Se conservan los límites comerciales existentes y la liberación de reservas/cupo una sola vez. Si una reserva es inconsistente, se hace rollback y se programa la revisión para la siguiente franja, evitando repetir en un bucle continuo.

## Pruebas

Desde `Backend`:

```bash
python -m unittest discover -s tests -v
```

Las pruebas opcionales `test_agenda_postgres.py` usan `ELECTROFACIL_TEST_POSTGRES`, una URL de una base PostgreSQL de pruebas. Cada caso crea y elimina su propio esquema. Verifican migración/reversión, recuperación, preparación, reprogramación, cancelación, señales tras commit/rollback y liberación de reservas en las franjas correspondientes. Esta variable solo corresponde a pruebas; no debe apuntar a producción.
