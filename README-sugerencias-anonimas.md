# Sugerencias anónimas

## Preparación

La implementación reutiliza tu entidad `domain/entities/miscelaneos/sugerencias.py`
del commit `24e00d1`. Se conservaron ese archivo y tu ajuste de estilos.

Desde `Backend`, con el entorno virtual activado:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

Instala las dependencias con `python -m pip install -r requirements.txt`; el filtro usa `better-profanity==0.7.0`. La migración `e8c71d40a932`, posterior a
`d2f6a9c84031`, crea la tabla `sugerencias` con exactamente estos campos:

| Campo | Tipo | Origen |
| --- | --- | --- |
| id | INTEGER, clave primaria | PostgreSQL |
| opinion | TEXT, obligatorio | Texto enviado por el cliente |
| fecha | TIMESTAMP WITH TIME ZONE | Fecha UTC del servidor |

Se añade un índice sobre fecha e ID para ordenar y filtrar el historial. La tabla
no guarda registro de usuario, correo, sesión ni otra relación de identidad.
La fecha y el ID no pueden enviarse desde el formulario.

## Operaciones y permisos

| Operación | Cliente | Trabajador | Administrador |
| --- | --- | --- | --- |
| POST /sugerencias/ | Sí | No | No |
| GET /sugerencias/ | No | No | Sí |

Ambas operaciones exigen una sesión vigente. Sin sesión devuelven 401; un rol
no autorizado recibe 403. El rol se obtiene de la cookie validada por el backend,
nunca del JSON. No existen endpoints para editar ni eliminar sugerencias.

El anonimato consiste en no vincular la sugerencia con la identidad en su tabla
ni en sus respuestas. Se autentica al cliente para permitir el envío; esto no
equivale a anonimato frente a registros técnicos del servidor o de infraestructura.
La interfaz pide no incluir datos personales en la opinión.

Ejemplo de alta:

```json
{
  "opinion": "Me gustaría encontrar más variedad de componentes."
}
```

La opinión se recorta en sus extremos, debe contener texto y admite hasta 5000
caracteres. El backend rechaza campos adicionales como registro, fecha o rol.
Antes de guardar se valida el contenido con `better-profanity` y un diccionario configurable de palabras y expresiones inapropiadas en español de México.

Ejemplo de consulta administrativa:

```text
GET /sugerencias/?fecha=2026-10-30&zona_horaria=America/Mexico_City&limite=20&desplazamiento=0
```

El filtro de fecha es opcional. El servidor transforma ese día local en un
intervalo UTC antes de consultar y paginar. El orden es más reciente primero,
con desempate por ID. Se admiten límites entre 1 y 100 y desplazamiento no negativo.

## Arquitectura hexagonal

Todos los archivos de entidad, puertos, modelos, esquemas, repositorios, routers
y casos de uso se encuentran en las respectivas carpetas `miscelaneos`.

- **Dominio:** se reutiliza `Sugerencia`. `permisos_sugerencias.py` determina
  quién puede enviar/consultar y normaliza la opinión. No importa FastAPI ni SQLAlchemy.
- **Puerto:** `sugerencias_repository.py` expone únicamente `crear` y `obtener_todos`.
- **Aplicación:** `sugerencias_UC/Crear.py` valida permiso y texto y asigna la
  fecha del servidor. `ObtenerTodos.py` valida permiso, paginación y filtro de día.
  Los casos de uso reciben el puerto del repositorio y un rol, sin guardar identidad.
- **Persistencia:** `postgres_sugerencias_repository.py` convierte entre entidad y
  modelo, guarda en una transacción y filtra antes de aplicar offset/limit.
- **HTTP:** `sugerencias_router.py` ofrece solo POST y GET; los DTO delimitan
  entrada/salida. Las dependencias de `dependencias/sugerencias.py` reutilizan
  la sesión existente y traducen las reglas de permiso a respuestas 403.
- **Base de datos:** `sugerencia_model.py`, registro en `models/__init__.py` y la
  nueva revisión Alembic permiten crear y descubrir la tabla.

## Interfaz

- **MiSesion, solo cliente:** botón «Sugerencias» que abre `/AnadirSugerencia`.
- **AnadirSugerencia:** título, cancelar, campo de opinión, ayuda y envío de ancho
  completo. Se conservan texto y errores si falla la petición. El botón se bloquea
  durante el envío para evitar dobles clics.
- **AgradecimientoSugerencia:** se muestra tras un 201; permite volver a Principal.
  La navegación reemplaza la entrada del formulario y evita volver a él desde el
  agradecimiento mediante el botón Atrás. Recargar no reenvía la petición.
- **Panel del administrador:** botón «Ver historial de sugerencias».
- **Sugerencias:** filtro de fecha, filas con opinión y fecha, lista con scroll,
  estados de carga/error/vacío y navegación entre páginas.
- El trabajador no tiene accesos al módulo. Las rutas de alta/agradecimiento
  también comprueban el rol; la consulta solo se registra en las vistas del administrador.

Se separan responsabilidades en `services/sugerencias.js`, `useEnviarSugerencia`,
`useSugerencias`, `FilaSugerencia`, las tres páginas y `styles/sugerencias.css`.
El historial utiliza su propio hook porque filtra y pagina en el servidor; no
descarga todas las sugerencias mediante el cargador general de App.

Se reutiliza el cliente HTTP existente: cookies HttpOnly, gestión global de 401,
mensajes de error y cancelación con AbortController. La lectura pide 21 registros,
muestra 20 y usa el adicional para saber si existe una página siguiente.

## Herramientas utilizadas

- **ZoneInfo:** herramienta estándar de Python para interpretar zonas como
  America/Mexico_City y convertir límites de días a UTC, incluidos cambios de horario.
  Usa la dependencia tzdata que ya estaba declarada.
- **ResizeObserver:** API nativa del navegador que observa el tamaño del párrafo.
  Permite saber si la opinión desborda las dos líneas visibles y mostrar «Ver más»
  únicamente cuando es necesario. «Ver menos» recupera el resumen y el observador
  se desconecta al desmontar la fila.
- **URLSearchParams e Intl:** APIs ya usadas en el proyecto para construir la
  consulta y obtener la zona del navegador. Esa misma zona se utiliza al presentar
  las fechas y al elegir el día del filtro.

La opinión se presenta como texto de React, sin inyectar HTML.

## Verificación

Se revisó en PostgreSQL aislado, FastAPI y navegador:

- Upgrade/downgrade/upgrade de esta revisión desde `d2f6a9c84031`; tabla de tres
  columnas sin claves foráneas de usuario.
- Matriz de permisos: 401 sin sesión, altas de cliente y consulta de administrador;
  rechazos del trabajador y de las operaciones cruzadas de cliente/administrador.
- Texto vacío, solo espacios, longitud máxima y campos adicionales rechazados.
- Ausencia de rutas de modificación/eliminación.
- Paginación sin solapamiento y límites de día local alrededor de medianoche UTC.
- Flujo MiSesion → formulario → agradecimiento, error/reintento conservando texto,
  filtro, lista vacía, paginación, expansión de opiniones y accesos por rol.
- Anchos 390, 768 y 1280 px sin desbordamiento horizontal ni errores JavaScript.

No se modificó la base de datos del usuario ni se añadieron suites de pruebas
al repositorio. No se hicieron commits ni push.


## Filtro de lenguaje

El caso de uso de creación comprueba el texto antes de acceder al repositorio, incluso si la petición se envía directamente al backend. El análisis es local; no usa una API de moderación ni requiere claves adicionales. No cambia la tabla ni requiere una migración nueva.

La lista está en `Backend/app/domain/policies/palabras_inapropiadas_mx.txt`. Añade una palabra o expresión completa por línea; las líneas que empiezan con `#` son comentarios. Reinicia el backend al modificarla. La lista inicial incluye insultos y expresiones habituales de México, plurales y algunas expresiones comunes en Internet; no es exhaustiva ni está ordenada por frecuencia.

Se normalizan mayúsculas, acentos, caracteres de ancho completo y separadores habituales. Se detectan algunas sustituciones numéricas y palabras escritas letra por letra. Solo se usa la versión normalizada para analizar: el texto aceptado se conserva con sus acentos y formato, salvo los espacios exteriores que ya eliminaba el módulo. No se registran las opiniones rechazadas ni las palabras detectadas en los logs.

El rechazo devuelve HTTP 422 con `codigo=SUGERENCIA_LENGUAJE_INAPROPIADO`, un mensaje para corregir la opinión y `tono=peligro`. El formulario muestra un aviso rojo, conserva lo escrito y no navega al agradecimiento hasta que el servidor confirme el guardado. El cliente puede corregirlo y volver a enviar.

El filtro es léxico: no interpreta intención o contexto y no garantiza detectar todas las evasiones. Evita añadir fragmentos o términos ambiguos aislados como «madre»; «La tarjeta madre está dañada» y críticas como «La atención fue mala» deben seguir admitiéndose. Amplía la lista comprobando ejemplos válidos y ofensivos con las pruebas de `Backend/tests/test_lenguaje_sugerencias.py`.
