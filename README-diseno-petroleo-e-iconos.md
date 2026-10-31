# Diseño petróleo y menta e iconos de categorías

La [actualización de contraste](README-contraste-secciones.md) añade tarjetas
petróleo con texto blanco e iconos sobre blanco siguiendo las capturas posteriores.

Actualización posterior: los [indicadores de carga](README-indicadores-carga.md)
añaden skeletons y spinners a petición del usuario, manteniendo la paleta y los bordes.

Se utilizó el último PDF adjunto, «ElectroFacil · Interfaces actualizadas.pdf»,
de 46 páginas. Se conservan las operaciones implementadas y las páginas existentes;
las pantallas del PDF que describen funciones todavía pendientes no habilitan esas
funciones por sí mismas, por ejemplo la verificación de correo.

## Preparación

Desde Backend, con el entorno virtual activado:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

No se añadieron dependencias. La revisión `f1a8c394b620`, después de `e8c71d40a932`,
añade `categorias.icono_url TEXT NULL` conservando las categorías existentes.
La carpeta predeterminada es `Backend/media/iconos`; puede cambiarse con
`CATEGORY_ICON_DIR`. Los archivos de media no se versionan y necesitan almacenamiento
persistente y respaldo en el servidor, igual que imágenes y documentos.

## Imágenes e iconos que añadirás

No se añadieron PNG ni SVG al repositorio. Las referencias están centralizadas
en `src/app/recursosVisuales.js` mediante `import.meta.glob`, una función de Vite
que incorpora recursos locales al compilar. También funciona al añadir los archivos
durante desarrollo. No hay imports obligatorios que rompan la compilación si faltan.

En `Frontend/electrofacil-frontend/src/assets/imagenes`:

| Archivo | Pantalla |
| --- | --- |
| imagen1.png | Bienvenida |
| imagen2.png | Acceso |
| imagen3.png | Inicio de sesión |
| imagen4.png | Registro |
| imagen5.png | Referencia reservada para la verificación de correo del PDF, aún pendiente |

Sin una imagen se presenta el panel menta con el nombre del sitio, sin pedir un archivo inexistente.

En `src/assets/icons`, colocar los SVG exportados desde Tabler:

```text
iconoPedidos.svg
iconoInventario.svg
iconoReembolsos.svg
iconoAdministrarUsuarios.svg
iconoPagos.svg
iconoHistorialDeNotificaciones.svg
iconoVerCategorias.svg
iconoVerHistorialDeSugerencias.svg
```

Los alias adicionales están en el README de esa carpeta. No hace falta instalar
la biblioteca React de Tabler cuando se utilizan sus SVG exportados.
El panel conserva un espacio y su texto si todavía falta el archivo.

## Diseño y organización

`styles/tema-petroleo.css`, importado después de los estilos existentes, concentra
la paleta y las reglas comunes. Petróleo `#223f50`, menta `#50ae94`, fondo `#f7faf9`,
superficies blancas y variantes pastel del PDF. Todos los textos se mantienen negros;
la sidebar usa petróleo alrededor de botones claros para conservar el contraste.

Botones en negrita y bordes de **2 px** en controles, botones, tarjetas, recuadros,
topbar y sidebar. Los indicadores de foco son contornos de accesibilidad separados.
Se respeta la lectura de izquierda a derecha. No se añadieron animaciones,
transiciones, skeletons ni esperas simuladas.

Se conservan listas con scroll, límites de imagen, formularios y navegación por URL.
La distribución de paneles y tarjetas se ajusta a columnas simétricas y se reorganiza
en móvil. Inventario presenta añadir producto/historial y categoría/informes en dos
filas; en el alta de producto, guardar y cancelar quedan juntos en la columna derecha.
La bienvenida utiliza el contenido del PDF en lugar de sus antiguos textos de ejemplo.
Las listas con pocos registros siguen mostrando únicamente sus datos reales.

## Estado de botones

`componentes/Boton.jsx` centraliza los clics asíncronos: si una acción devuelve una
promesa, cambia texto y color, se deshabilita y evita repetirla mientras se resuelve.
Al terminar recupera su estado; los errores no gestionados por el coordinador se
presentan junto al botón. Se mantienen las props y acciones existentes.

Los formularios conservan sus estados reales de envío y sus mensajes específicos;
el tema aplica el color de espera mediante `aria-busy`. La búsqueda muestra
«Buscando...» mientras el listado de productos está cargando. La navegación local
inmediata no tiene una espera artificial; el color de pulsación cambia con `:active`.
Las acciones aún no conectadas al backend conservan su aviso existente.

## Subir y sustituir SVG de categoría

El formulario Añadir/Editar categoría admite un solo icono opcional. Al guardar:

1. Guarda los datos JSON de la categoría.
2. Si hay archivo, envía multipart a `POST /categorias/{id}/icono`.
3. El endpoint exige sesión y rol trabajador/administrador; el caso de uso también
   aplica la política de permisos. Un cliente no puede subir iconos.
4. `GuardarIcono` coordina el puerto `AlmacenIconos` y el repositorio de categorías.
5. `IconosLocales` valida el SVG y lo guarda con UUID en su carpeta independiente.
6. El repositorio bloquea la fila y sustituye únicamente `icono_url`. Después del
   commit se elimina el archivo anterior. Si falla la BD, se limpia el nuevo.
7. StaticFiles sirve `/media/iconos/<uuid>.svg`. El mismo `IconoCategoria.jsx` y
   la misma referencia se utilizan en Principal y en la sidebar.

No seleccionar un archivo conserva el icono actual. Si el alta se confirma pero
falla la subida, el formulario informa y recuerda el ID para reintentar sin crear
otra categoría. La referencia no se acepta desde el JSON de alta/edición.
La limpieza fallida por permisos de disco se registra en el backend; puede requerir
retirar un archivo sobrante manualmente, ya que disco y PostgreSQL no comparten transacción.

## Validación SVG y herramientas

Límite de 128 KB y hasta 1000 elementos. `xml.etree.ElementTree`, de la biblioteca
estándar de Python, analiza el contenido. Antes de analizar se rechazan DTD y
entidades; después se permiten solo geometrías y atributos estáticos habituales
de Tabler (path, circle, rect, line, etc.). No se aceptan scripts, eventos, CSS,
animaciones, imágenes incrustadas ni referencias externas. Los SVG fuera de este
subconjunto se rechazan con un mensaje; no se guardan sin validar.

Se serializa el árbol validado y se ignora el nombre original del archivo.
En el navegador se usa `<img>`; nunca `dangerouslySetInnerHTML` ni SVG insertado en el DOM.
Los iconos empaquetados del panel son recursos estáticos diferentes de los iconos
que el personal carga y comparte desde la base de datos.

## Verificación

- Migración upgrade/downgrade/upgrade desde la revisión anterior, conservando categorías.
- SVG válido, sustitución, lectura pública y permisos 401/403.
- Rechazo de HTML, scripts, eventos, referencias externas, entidades y exceso de tamaño.
- Alta de categoría con SVG desde el navegador y referencia idéntica en catálogo/sidebar.
- Navegación por las pantallas de cliente, trabajador, administrador y acceso, con
  colecciones reales de una base aislada, a 390, 768 y 1280 px sin desbordamiento horizontal.
- Botón de login y botón compartido de cierre de sesión con texto/color de espera
  y recuperación después de un error.

No se añadieron pruebas al repositorio ni se modificó la base de datos del usuario.
No se hicieron commits ni push.
