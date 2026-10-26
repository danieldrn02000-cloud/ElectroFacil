# Corrección de acciones y registro con inicio de sesión

> Documento histórico: los módulos locales de demostración y sus dependencias
> ya fueron retirados. Consulta [el estado actual](./README-categorias-reales.md).

## Problema del commit `bb78982`

`accion` se había movido fuera de `App.jsx`, pero seguía accediendo a variables
locales como `setSesion`, `productos`, `navegar` y `aviso`. Importar una función
no le da acceso al ámbito del componente que la llama. Además, `onAccion` ya
no se estaba pasando desde App al coordinador.

## Archivos y responsabilidades

- `src/hooks/useAccion.js`: exporta `useAccion(dependencias)` y devuelve la
  función async `accion(nombre, datos)`. Conserva el switch y sus comentarios.
  Recibe explícitamente la navegación, los setters, los datos de demostración
  y el callback opcional. Los errores de autenticación siguen llegando al formulario.
  También reconoce `anadir-pedido-fisico`, que es el nombre emitido por la
  pantalla del trabajador, y conserva el alias anterior con `ñ`.
- `src/hooks/useDatosPrueba.js` (nuevo): concentra importaciones de mocks,
  inicialización de listas, movimientos y carritos de demostración. No almacena
  la sesión ni al usuario autenticado.
- `src/mocks/datos.js`: conserva los datos anteriores y añade
  `movimientosIniciales`, que antes se construía directamente en App.
- `src/App.jsx`: compone los hooks y conecta sus dependencias. El usuario real
  empieza en `null`; no se utiliza un usuario ficticio como identidad inicial.
- `src/pages/inicio/Registro.jsx`: mantiene las validaciones y comentarios;
  evita envíos simultáneos y ofrece recuperación si la cuenta se creó pero
  falló el login posterior.

## Flujo de registro

1. El formulario valida los datos y llama a `accion("registrar", datos)`.
2. `useAccion` espera `registrarCliente(datos)` (`POST /usuarios/`).
3. Solo si el registro funcionó, llama al servicio de inicio de sesión con
   `usuario_registro`, `password` y `tipo_sesion: "cliente"`.
4. La cookie HttpOnly la configura el backend. El navegador la recibe gracias
   a `credentials: "include"`, que ya estaba configurado en el cliente HTTP.
5. La función interna `autenticar` actualiza sesión y perfil y abre Principal
   para el cliente. El login explícito reutiliza esa misma función.

Se conserva el contrato actual del backend: el registro recibe la contraseña
original en el campo llamado `password_hash`; el backend genera Argon2. Al
iniciar sesión, ese mismo valor se envía en el campo `password`. No se guarda
la contraseña en estado de React, localStorage ni archivos.

Las dos peticiones no son una transacción única. Si el registro falla, el
formulario muestra el error y no intenta el login. Si la cuenta se creó y el
login falla, muestra ese resultado parcial y el botón “Ir a iniciar sesión”.
El formulario bloquea nuevos registros para no crear un intento duplicado.

`onAccion` conserva su contrato anterior: cuando se proporciona, reemplaza el
switch completo y debe encargarse de sus operaciones, navegación y estado.

## Conceptos utilizados

No se añadieron bibliotecas, dependencias ni herramientas de producción.

- **Cierre de JavaScript (closure):** la función `accion` devuelta puede usar
  las dependencias recibidas por `useAccion`. Se obtiene una función nueva en
  cada render para utilizar los datos actuales; no se necesita `useCallback`.
- **Inicialización diferida de useState:** pasar `() => valor` evita volver a
  clonar los datos en cada render.
- **structuredClone:** función nativa que copia los mocks, incluidos objetos
  anidados. Así cada instancia tiene datos independientes y no modifica las
  constantes originales. Requiere un navegador moderno.
- **useRef:** mantiene un bloqueo inmediato durante el envío, además del
  estado visual `enviando`, para evitar solicitudes simultáneas.

## Alcance

Categorías, productos, pedidos, reembolsos, administración y carritos siguen
siendo demostraciones locales. Separar sus estados no los conecta a PostgreSQL.
Restaurar la sesión al recargar y revocarla realmente al cerrar sesión siguen
fuera de este cambio. No se modificaron backend, migraciones ni cookies.

## Revisión

Desde `Frontend/electrofacil-frontend`:

```bash
npm run lint
npm run build
```

Para revisar el flujo real, ejecuta el backend en el puerto 8000 y `npm run dev`.
La cadena histórica de Alembic conserva el bloqueo ya descrito en el README
principal; una verificación con tablas aisladas no valida esas migraciones.

### Resultados de la revisión realizada

- Lint y compilación completados correctamente.
- Registro real `201`, seguido de login real `200`, cookie HttpOnly y Principal.
- Perfil con nombre y correo del formulario, sin identidad ficticia.
- Agregar y quitar un producto del carrito de demostración funcionan con el
  coordinador extraído y sus estados compartidos.
- Correo rechazado por el backend: muestra el mensaje y no intenta login.
- Registro duplicado: muestra el error `409`.
- Caída simulada del login después de un registro real: explica que la cuenta
  existe y permite iniciar sesión manualmente sin repetir el registro.
- Recuperación mediante login real completada; sin errores JavaScript.

Se usaron Chromium y Playwright ya disponibles para revisar el navegador,
sin añadir una suite de pruebas ni dependencias al proyecto. La comprobación
de backend utilizó PostgreSQL aislado con las tablas de usuarios y sesiones
creadas desde sus modelos. Esa base desechable se eliminó al terminar.
