# Retirada de datos de ejemplo y categorías reales

## Instrucciones leídas

No se encontró `agents.md` ni `AGENTS.md` en el repositorio o sus directorios
superiores. Se leyeron las reglas existentes en
`.agents/skills/Skill para desarrollar ElectroFacil.md` y se conservaron los
comentarios que siguen siendo aplicables. No se hizo commit ni push.

## Problema que se corrigió

El commit `bbbbe69` eliminó los archivos de datos e inicialización, pero App
todavía importaba `useDatosPrueba` y accedía a variables que ya no existían.
`useAccion` y App también conservaban modificaciones locales, generación de
identificadores y construcción de pedidos. El historial podía volver a entregar
objetos guardados en la etapa anterior.

Se retiraron esas dependencias y simulaciones sin eliminar páginas ni sus
componentes de presentación. Los registros solo aparecen cuando proceden de una
fuente conectada. En esta etapa esa fuente es exclusivamente la API de categorías,
además de los flujos de autenticación y perfil que ya estaban conectados.

## Recorrido de categorías

```text
Principal / SideBar / Categoria
  → App: useCategorias(sesion)
  → services/categorias.js
  → clienteHttp.js: GET /categorias/?limite=100&desplazamiento=...
  → router y caso de uso de categorías existentes
  → repositorio PostgreSQL existente
```

No se modificaron el backend, el esquema ni las migraciones. El backend lee las
categorías de la base configurada en su `DATABASE_URL`. La interfaz recibe los
campos reales `id`, `nombre` y `activa`; sus botones conservan la misma estructura
y las clases CSS anteriores. El cliente no introduce un filtro de activa nuevo:
presenta la lista tal como la devuelve el endpoint, incluidas las inactivas si
están en la respuesta. Esa política puede ajustarse después según el rol.

El servicio consulta páginas de 100 registros hasta que la respuesta contiene
menos de 100, para no ocultar las categorías que excedan el límite del endpoint.
La consulta no usa caché HTTP. No hay arrays de respaldo ante errores.

## Archivos nuevos y motivos

- `services/categorias.js`: adapta el endpoint existente y recorre su paginación.
  Solo realiza GET; no crea, modifica ni elimina categorías.
- `hooks/useCategorias.js`: consulta después de autenticar; controla carga,
  resultado, error, cancelación y reintento. Descarta resultados de sesiones o
  reintentos anteriores y no bloquea los otros módulos si falla el catálogo.
- `componentes/EstadoCategorias.jsx`: comparte los estados de carga/error y el
  reintento entre la barra lateral y las páginas que necesitan categorías.
- `app/modulosPendientes.js`: declara contratos de listas vacías, sin registros,
  generadores ni estado mutable. Sirve para que las interfaces puedan seguir
  utilizando map/filter/reduce mientras se conectan los servicios restantes.

## Archivos modificados

- `App.jsx`: elimina importaciones y variables rotas, setters y construcción de
  pedidos locales. Combina categorías reales con contratos vacíos. La búsqueda
  abre Productos sin inventar una categoría con id 0.
- `useAccion.js`: conserva registro, login, cierre de sesión, callback opcional y
  switch. Las operaciones pendientes muestran “Esta operación aún no está
  disponible.”, sin fabricar registros, totales persistidos ni éxitos aparentes.
- `rutas.js`: recupera la selección desde la colección actual por ID. No toma
  objetos del historial como si fueran registros vigentes.
- `useNavegacion.js`: guarda la identificación de la página y el ID de la URL,
  sin snapshots de registros. Conserva las rutas, Atrás/Adelante y Volver.
- `Principal.jsx` y `SideBar.jsx`: conservan el diseño de sus botones. Distinguen
  la lista vacía de carga/error; no muestran categorías inventadas.
- `useMiSesion.js` y `MiSesion.jsx`: se actualizaron comentarios obsoletos;
  la consulta del perfil autenticado conserva su funcionamiento.

Los formularios, tarjetas, filtros, tablas y páginas de detalle siguen en el
proyecto. Para mostrar sus datos futuros se sustituirá la fuente vacía por el
hook y servicio correspondiente, adaptando el DTO si sus nombres difieren del
contrato visual. No hay que reconstruir la presentación.

Un enlace a una categoría espera a que cargue la consulta y resuelve el ID real.
Un producto o pedido aún no conectado no se recupera de un objeto antiguo: muestra
la pantalla de elemento no disponible sin borrar su interfaz del código.

## Conceptos y herramientas

No se añadieron dependencias. Se reutilizan fetch, AbortController, hooks de React
y URLSearchParams, ya presentes. Object.freeze es una función nativa de JavaScript
que impide modificar los contratos vacíos compartidos. No los convierte en datos
de ejemplo ni se utiliza para almacenar respuestas del servidor.

La paginación separa las peticiones por `limite` y `desplazamiento`. Por ejemplo,
205 categorías necesitan respuestas de 100, 100 y 5 registros. No cambia el
formato visual: cuando termina la consulta se entrega una sola lista a las vistas.

## Verificación realizada

- Lint y compilación correctos; no quedan importaciones ni referencias de ejecución
  a mocks, useDatosPrueba, datosPrueba o las operaciones locales de demostración.
- Lectura real con FastAPI y PostgreSQL aislado: 205 categorías recuperadas en
  tres páginas y mostradas en el catálogo existente.
- Categoría fuera de la primera página, recarga y lectura del nombre actualizado
  directamente en la base, sin usar snapshots del historial.
- Error HTTP 503 visible sin categorías de respaldo y recuperación con Reintentar.
- Base sin categorías: mensajes de lista vacía y ningún enlace inventado.
- Productos, pedidos, reembolsos y carrito vacíos; interfaces administrativas de
  usuarios, pedidos, reembolsos, historial, informes e inventario conservadas.
- Formulario de categoría visible pero sin alta local ni peticiones de escritura.
- Una selección antigua inyectada en history.state no vuelve a mostrarse como producto.
- Sin errores JavaScript en la revisión del navegador.

Se reutilizaron Chromium y Playwright disponibles, sin añadir una suite de pruebas.
Los registros utilizados para la comprobación solo existían en una base desechable,
no en el frontend ni como fallback. La base y credenciales de revisión se eliminaron
al terminar. Estas comprobaciones no acceden a la base local del usuario ni validan
la cadena histórica de Alembic.
