# Cancelar el proceso de pago

En ProcesandoPago se añadió un botón rojo compacto, **Cancelar proceso de pago**. Solicita la cancelación real del intento; no se limita a abandonar la pantalla.

El backend comprueba sesión y propiedad, guarda estado cancelando y busca todos los pagos asociados. Si ya existe uno aprobado, se confirma el pedido y se muestra PedidoRealizado, sin ejecutar reembolsos. Se conserva la reserva de ese pedido.

Si no está aprobado, solicita al proveedor vencer la preferencia y vuelve a consultarla para verificar expires, fecha de vencimiento y referencia. Espera al menos sesenta segundos después de esa confirmación para dar margen a operaciones que estuvieran en tránsito. Luego intenta cancelar pagos pendientes/en proceso/autorizados, vuelve a consultarlos por ID y hace otra búsqueda completa. Solo libera las reservas si las respuestas permiten confirmar la cancelación. Un error, una respuesta incompleta o un estado desconocido conserva las reservas y deja diagnóstico en los logs.

La espera de sesenta segundos es una precaución, no una garantía de atomicidad entre Mercado Pago y PostgreSQL. Si se detecta posteriormente un cobro aprobado de un intento cuyas reservas ya fueron liberadas, se guarda el payment ID y el estado revision. Se registra MP_LATE_APPROVAL y se informa al cliente que contacte al personal y no vuelva a pagar. No se crea un pedido sin stock ni se hace un reembolso automático. Se requiere conciliación manual de ese caso.

La liberación disminuye stock_reservado, recalcula disponible y devuelve el cupo de la franja. El stock físico no aumenta. Un movimiento de inventario con clave única y la marca reservas_liberadas_en impiden aplicar dos liberaciones al mismo intento. El carrito conserva sus artículos y puede usarse nuevamente tras confirmar la cancelación.

Al terminar, la interfaz vuelve al carrito. Mientras se confirma, muestra el estado de cancelación y deshabilita abrir la pasarela o reintentar ese intento. Una respuesta vieja de la consulta anterior no puede sustituir el resultado de la solicitud de cancelación.

Una tarea del backend recupera al arrancar los intentos cancelando y programa únicamente sus revisiones pendientes; sin pendientes espera señales de PostgreSQL, sin consultar cada quince segundos. Véase [la agenda y sus requisitos de migración](README-avisos-y-cancelaciones-sin-sondeo.md). Así, la cancelación puede continuar si se cierra el navegador. Se utilizan los bloqueos de usuario e intento y el mismo orden de inventario/franja del checkout. La cancelación no utiliza la cookie del cliente para contactar al proveedor, sino las credenciales privadas existentes del vendedor.

## Migración

Desde Backend, con el entorno virtual activo:

```powershell
alembic upgrade head
```

La revisión c153d98f143a, posterior a b042c87e032f, añade cancelacion_solicitada_en y reservas_liberadas_en. No se modificó .env ni se migró la base externa. No se añadieron dependencias.

Rutas y archivos principales:

- POST /checkout/{id}/cancelar: solo el cliente propietario.
- cancelacion_checkout.py: conciliación, comprobación del pago y liberación.
- cancelaciones_checkout.py: recuperación en segundo plano.
- mercado_pago.py: expiración de preferencia, cancelación de pago y búsquedas completas mediante SDK.

Se corrigió además la llamada mal escrita _asegurarb_credenciales por _asegurar_credenciales: sin esa corrección la confirmación de un pago aprobado fallaba antes de generar el pedido.

## Verificación

Pruebas con SDK y proveedor simulados: preferencia efectivamente vencida, respuesta incompleta, cancelación seguida de consulta por ID, aprobación previa, liberación repetida, fallo remoto, propiedad y aprobación tardía. Las pruebas transaccionales utilizan SQLite local con una copia del esquema sin restricciones específicas de PostgreSQL; no validan sus bloqueos concurrentes ni reemplazan una prueba de integración contra Mercado Pago real.

Pasaron 30 pruebas Python, lint, build y pruebas Node. Chromium comprobó botón compacto rojo y resultados de cancelación, aprobación y error con endpoints simulados. No se cancelaron cobros reales.

El conciliador pausa en revision los errores permanentes y conserva reservas; una consulta manual puede retomarlos después de corregir la causa. La pantalla limita la espera automática a un minuto sin convertir ese límite en cancelación financiera. Véase [Diagnósticos de confirmación](README-diagnosticos-confirmacion-pago.md).

El regreso sin ningún pago registrado tiene una vía específica sin la espera fija de sesenta segundos: [Regreso sin pagar](README-regreso-sin-pagar.md). La cancelación manual de operaciones registradas conserva su comprobación diferida.
