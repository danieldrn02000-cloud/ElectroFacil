# Correos de recolección y detalle de inventario

Los pedidos preparados generan correo mediante el Resend existente. Se conservan las variables `RESEND_API_KEY` y `RESEND_FROM_EMAIL`; no se añadieron bibliotecas ni servicios. Las pruebas usan un proveedor simulado y no envían correos reales.

`correos_pedido.py` decide qué aviso corresponde. `correos_pedidos.py` encola y procesa registros durables en la tabla `notificaciones`. Marcar listo guarda el primer correo en la misma transacción. Una tarea del lifespan lo envía según su próxima fecha persistida y se despierta con señales PostgreSQL, sin un sondeo por minuto ni peticiones adicionales desde el navegador. Véase [la agenda de correos y vencimientos](README-agenda-correos-y-vencimientos.md). El servidor debe permanecer encendido. Las revisiones de vencimiento conservan sus franjas de diez minutos.

Se envía el aviso de listo, recordatorio a la hora, aviso de prórroga y advertencia dos horas antes del límite final. Se mantienen los plazos vigentes en días hábiles, desde la programación o preparación, lo que ocurra después; el primer mensaje incluye la fecha límite real. El aviso de prórroga espera tanto 24 horas desde listo como el límite de retiro real, para no anunciar una prórroga que todavía no comenzó. Las fechas se muestran en hora de Ciudad de México.

Cada pedido/preparación/tipo tiene una clave única, reutilizada con la idempotencia de Resend. Los fallos se guardan sin detalles sensibles y se reintentan hasta cinco veces. Entregar, cancelar o reprogramar invalida los correos de la preparación anterior. Después de una interrupción se envía solo el recordatorio vigente más reciente, evitando acumular mensajes obsoletos. Los mensajes no incluyen tokens, QR ni contraseñas. Se bloquea el pedido durante el envío para coordinarlo con cambios simultáneos de estado.

La barra lateral abre y cierra progresivamente; su contenido cerrado usa `inert` para que no reciba foco. Se respeta movimiento reducido.

El historial de **inventario**, conforme a las imágenes, incorpora etiquetas legibles, colores por tipo y botón Ver detalles. La ruta `detalle_movimiento/{id}` funciona al recargar y conserva la autorización del personal. El detalle muestra fecha, evento, producto, registro/rol responsable, pedido y existencias físicas y reservadas anteriores y posteriores.

Para conservar esas existencias históricas se añaden fotografías a cada nuevo movimiento mediante un listener `before_flush` de SQLAlchemy. Esto cubre ventas, reservas, entregas, abastecimientos y liberaciones sin reconstruir el pasado desde el stock actual. Los movimientos antiguos muestran No registrado en los campos que no existían.

Aplica la migración **a031b76f921d**, posterior a f29c01ad673e, desde Backend con el entorno virtual activo:

```powershell
alembic upgrade head
```

No se modificó `.env` ni la base externa. La migración añade campos opcionales y conserva los registros previos. Revertirla elimina las fotografías nuevas.

Validación: lint/build de frontend, pruebas Node existentes y 13 pruebas Python. PostgreSQL aislado verificó upgrade/downgrade/upgrade, fotografías de stock, envío simulado, ausencia de duplicados, recordatorio y supresión después de cancelar. Chromium verificó navegación al detalle, cierre/apertura progresivos, inert y anchos 390/768/1280 sin desbordamiento ni errores JavaScript.
