# Entrega mediante QR, código o contraseña

## Flujo

Al crear un pedido programado se generan un token con `secrets.token_urlsafe(32)` y un código de seis dígitos con `secrets.randbelow`, conservando ceros iniciales. El QR representa `electrofacil:recoger:<pedido>:<token>`; no es una URL que efectúe una entrega al abrirse. El cliente puede mostrarlo desde la confirmación o los detalles, en un diálogo que ocupa la pantalla y se cierra con X o Escape.

El QR y el código pueden consultarse mientras el pedido está pendiente, pero solo autorizan la entrega una vez preparado. Siguen siendo válidos durante una prórroga si el pedido ya estaba listo y no venció el límite final. Se rechazan al alcanzar ese límite, aunque todavía no haya llegado la revisión automática de la próxima franja. Al entregar o cancelar automáticamente se eliminan los hashes y el contenido cifrado; las comprobaciones de estado impiden reutilizarlos.

El personal abre el pedido seleccionado, pulsa **Entregar pedido** y elige efectivo o tarjeta antes de identificar al cliente. Después puede:

1. Abrir la cámara: `@zxing/browser` decodifica el QR, comprueba el ID del pedido y envía el token al backend. Una validación correcta entrega inmediatamente.
2. Escribir los seis dígitos y pulsar **Validar código y entregar**.
3. Pedir al propietario que escriba su contraseña y pulsar **Validar contraseña y entregar**. Se comprueba el hash de la cuenta propietaria del pedido, no la del trabajador.

Los tres métodos comparten la misma transacción de entrega: autorización del personal, pedido bloqueado, estado vigente, identificación, productos preparados, reservas y stock físico, pago físico, historial e invalidación de códigos. Dos solicitudes simultáneas producen una sola entrega. Los reintentos posteriores reciben un error de estado y no descuentan existencias otra vez. Las ventas inmediatas en mostrador conservan su flujo actual, sin estos códigos.

La cámara se detiene al leer, cerrar o abandonar la pantalla, y también si se cancela la apertura mientras se conceden permisos. Si no está disponible, se puede cerrar el lector y usar las alternativas. La contraseña se borra del formulario al enviar; no se incluye en URLs, avisos, almacenamiento del navegador ni errores de validación.

## Protección y almacenamiento

El token se verifica mediante SHA-256 y el código mediante HMAC ligado al pedido. Para volver a mostrar ambos al propietario se guarda una copia cifrada con Fernet de `cryptography`, que autentica el contenido además de cifrarlo. La clave se deriva con un propósito específico de **REGISTRATION_CODE_SECRET**; debe tener al menos 32 caracteres y conservarse estable. Cambiar ese secreto impide recuperar los códigos cifrados existentes.

Solo un cliente propietario y autenticado puede obtener QR y código. El personal y otros clientes no pueden consultarlos por esta ruta. Las lecturas generales excluyen los hashes, el cifrado y los contadores de intentos. La respuesta de códigos usa `Cache-Control: no-store, private`; el frontend solo mantiene sus datos en memoria y deja de mostrarlos al entregar o cancelar.

Cinco identificaciones incorrectas bloquean temporalmente ese pedido durante cinco minutos, para limitar intentos sobre el código corto o la contraseña. El contador y el bloqueo están en PostgreSQL y coordinan todos los procesos. Un fallo no cambia pago, inventario ni estado del pedido. Una entrega correcta limpia el contador.

Los pedidos programados anteriores que todavía sean recogibles reciben sus códigos una sola vez al consultarlos o al prepararse, bajo bloqueo de fila. La migración no necesita generar secretos ni consultar el correo.

## API

- `GET /pedidos-flujo/{id}/recoleccion`: propietario; devuelve `{codigo, qr, valido}`, donde `qr` es una imagen SVG en una URL de datos y `valido` indica si ya está preparado dentro de su plazo.
- `POST /pedidos-flujo/{id}/entregar`: personal; exige `{metodo, identificacion, credencial}`. `metodo` es `efectivo` o `tarjeta`; `identificacion` es `qr`, `codigo` o `password`. `credencial` contiene únicamente la prueba escogida. El endpoint ya no permite entregar sin identificar al cliente.

El código corto se valida para el pedido abierto; no es un buscador global de pedidos. El lector rechaza un QR cuyo ID no coincide con el seleccionado. El backend vuelve a comprobar la prueba correspondiente y el estado; la lectura del QR por sí sola no autoriza nada.

## Instalación y migración

Con el entorno virtual activo, desde `Backend`:

```powershell
python -m pip install -r requirements.txt
alembic upgrade head
```

Bibliotecas nuevas: **qrcode 8.2**, para dibujar el QR como SVG, y **cryptography 48.0.1**, para proteger la copia recuperable. `secrets`, `hashlib` y `hmac` pertenecen a Python; `pwdlib` ya existía en el proyecto. El secreto de registro existente se reutiliza mediante derivación separada; no hace falta añadir una variable si ya está correctamente configurado.

Desde `Frontend/electrofacil-frontend`:

```powershell
npm ci
npm run dev -- --host 0.0.0.0
```

Se añadió **@zxing/browser** al package.json y al lockfile. La cámara requiere **HTTPS o localhost** y permiso del navegador; una IP de red local por HTTP no permite abrirla. En ese caso siguen disponibles código y contraseña. No hace falta comprar un servicio de QR.

La revisión `e17c52a940bd`, posterior a `d94ab761c032`, añade `recoleccion_cifrada`, `intentos_recoleccion` y `recoleccion_bloqueada_hasta`. Los hashes de recolección ya existían. Se probó upgrade/downgrade/upgrade en una base aislada; no se modificó `.env` ni se migró la base externa. Un downgrade elimina el cifrado y los contadores añadidos; volver a actualizar generará nuevos códigos para pedidos que ya no tengan la copia cifrada.

## Interfaces y alcance

La confirmación muestra método de pago, agenda y alternativas reales de identificación. Los detalles del cliente incorporan QR, código y **Ver producto**. Posteriormente se habilitaron la cancelación manual y la reprogramación: se describen en [Cancelación, reprogramación y roles](README-cancelacion-reprogramacion-y-roles.md). La cancelación invalida las credenciales; reprogramar conserva los códigos, pero exige preparar de nuevo antes de que autoricen la entrega. No se habilitan pagos virtuales.

## Pruebas

Pruebas unitarias, desde Backend:

```powershell
python -m unittest discover -s tests -p test_recoleccion.py -v
```

Se verificaron códigos con ceros iniciales, separación entre token y código, ámbito del pedido, cifrado, secreto incorrecto, contraseña del propietario y el instante exacto de vencimiento. Pruebas por API en PostgreSQL aislado: propiedad, estado pendiente, prórroga, vencimiento/cancelación, invalidación, bloqueo y desbloqueo de intentos, errores sin credenciales reflejadas, recuperación de pedidos anteriores y entrega concurrente única con conservación de stock/reservas.

Chromium decodificó el SVG generado mediante ZXing. Una cámara de video de prueba leyó el QR correcto y entregó, rechazó el de otro pedido y detuvo sus pistas al finalizar. También se probaron las entregas por código y contraseña desde la interfaz, QR completo con X/Escape, navegación al producto, creación con confirmación y pantallas a 390/768/1280 px.
