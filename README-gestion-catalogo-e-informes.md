# Actualización del informe semanal

La pantalla de informes ahora consulta ventas semanales directamente de la base de datos, con gráficas, comparación y prioridades de surtido. Véase [Informe semanal](README-informe-semanal.md). El listado de archivos descrito a continuación corresponde a la versión anterior.

# Gestión de catálogo e interfaz de informes

**Actualización:** la subida de imágenes descrita aquí como pendiente ya está
implementada. Ver [Imágenes de productos](README-imagenes-productos.md) para la
configuración y el flujo actual. La propuesta de imágenes de este documento
conserva el contexto del diseño anterior.

## Alcance

Según la aclaración de la captura, se actualiza **Informes**: encabezado, selector
semanal/mensual, filtros y filas con periodo, tipo, fecha y botón «Ver informe».
Ese botón queda deshabilitado; no abre ventanas, no descarga archivos y no carga
un iframe. Notificaciones conserva su interfaz actual.

Trabajador y administrador pueden añadir, editar, desactivar y reactivar
categorías y productos. Las acciones aparecen en Inventario y siguen disponibles
en los detalles del catálogo. Los filtros permiten consultar activos e inactivos.
Eliminar solicita confirmación y utiliza las bajas lógicas que ya tenían los
repositorios; no borra los registros ni los detalles de pedidos históricos.

## Backend y permisos

- `domain/policies/permisos_catalogo.py`: política compartida que permite gestionar
  catálogo únicamente a trabajador y administrador.
- `adapters/inbound/api/dependencias/sesion.py`: `requerir_personal` obtiene la
  identidad mediante `requerir_sesion`, aplica la política y devuelve 403 cuando
  falta permiso. Un usuario sin sesión recibe 401.
- Los routers de productos y categorías exigen esa dependencia en POST, PATCH y
  DELETE. El rol procede de la sesión validada, no de un campo del body.
- Los seis casos de uso de Crear, Actualizar y Eliminar vuelven a aplicar la
  política y requieren `rol_responsable` como argumento de palabra clave. Así se
  conserva la autorización también al invocarlos desde otra entrada de aplicación.
  El `*` de sus firmas obliga a escribir `rol_responsable=identidad.rol`.
- La edición conserva `stock_referencia` salvo cambio explícito y recalcula el porcentaje informativo y `stock_disponible`. Sigue rechazando existencias menores que las
  unidades reservadas. Los nombres se recortan y admiten hasta 100 caracteres.
- El GET de categorías oculta las inactivas al cliente. Las lecturas de productos
  del cliente también excluyen las categorías inactivas. Personal conserva la
  información para editar y reactivar registros.

Esta política protege las escrituras de catálogo. No sustituye una revisión de
permisos de los demás módulos del sistema ni habilita sus acciones pendientes.

## Frontend: separación de responsabilidades

- `services/catalogo.js`: POST/PATCH/DELETE con los campos reales del DTO. Editar
  no envía `imagen_url`, por lo que una imagen existente se conserva.
- `utils/validarCatalogo.js`: valida nombre, categoría, precio, stock y referencia,
  y prepara los valores del formulario.
- `hooks/useFormularioCatalogo.js`: envío, bloqueo de doble submit y errores inline.
- `hooks/useAccionesCatalogo.js`: confirmación de baja, servicios, invalidación de
  lecturas y navegación después de una respuesta exitosa. Se conecta desde
  `useAccion.js` sin hacer crecer el switch con la implementación del catálogo.
- `componentes/GestionCatalogo.jsx`: listas de administración y filtro de estado.
  Los formularios de AnadirCategoria y AnadirProducto se reutilizan para editar.
- `App.jsx`: vuelve a consultar categorías y datos de la página tras una escritura.
  Una URL de edición con un ID inexistente muestra la página de elemento no
  disponible, en lugar de convertirla silenciosamente en un alta.
- `hooks/useFiltrosInformes.js` y `componentes/FilaInforme.jsx`: selección del listado
  y presentación de cada fila, separadas de la página.
- `styles/catalogo-informes.css`: estilos específicos, adaptación móvil y geometría
  del listado. Los estilos generales y la sidebar mantienen su distribución.

El formulario de producto usa `stock_fisico`, `stock_referencia` y
`doc_tecnico_url`. El antiguo campo `valor` no existe en el modelo ni en los DTO;
se utiliza el campo real de documento técnico opcional. El precio debe ser
positivo. La subida de imagen queda visible pero deshabilitada.

Las ediciones de stock utilizan el caso de uso de catálogo existente; no se añade
en esta tarea una nueva transacción de auditoría de movimientos de inventario.

## Cómo guardar imágenes en el backend en una próxima etapa

El archivo debe almacenarse fuera del frontend y de las rutas del equipo del
usuario. En la base se guarda su referencia, usando el campo existente
`productos.imagen_url`; no se guarda una ruta como `C:\\Users\\...` ni un blob URL
creado por el navegador.

Flujo recomendado:

1. Crear un endpoint de subida, por ejemplo `POST /productos/{id}/imagen`, con
   permiso de personal y recepción multipart/form-data.
2. El adaptador HTTP recibe `UploadFile`. Se comprueba el tamaño y el formato
   real; no basta con confiar en el nombre o el Content-Type enviados. Para esa
   etapa puede usarse una biblioteca de imágenes que valide y recodifique el
   contenido. El parser multipart de FastAPI requiere `python-multipart`, que no
   está declarado actualmente en requirements.txt; no se instala en esta tarea.
3. El caso de uso coordina un puerto de almacenamiento y el repositorio de
   productos. El dominio y la aplicación no reciben objetos UploadFile ni rutas
   específicas del sistema operativo; reciben datos/metadatos propios.
4. Un adaptador de disco guarda el archivo con un nombre generado, por ejemplo
   `storage/productos/<uuid>.webp`, evitando usar el nombre enviado como ruta.
   En producción debe ser un volumen persistente o almacenamiento de objetos,
   porque el disco temporal del proceso puede perderse al desplegar.
5. Se actualiza `imagen_url` con una referencia pública estable, por ejemplo
   `/media/productos/<uuid>.webp`. Si falla el guardado en base, se limpia el archivo
   recién creado; la imagen anterior se retira después de confirmar el reemplazo.
6. FastAPI puede servir el directorio mediante `StaticFiles`, o el proxy/CDN puede
   servir los objetos. Solo las imágenes destinadas al catálogo serán públicas;
   la subida sigue protegida por permisos.

Ejemplo orientativo para la etapa futura (no implementado ahora):

```python
from fastapi.staticfiles import StaticFiles

app.mount("/media/productos", StaticFiles(directory=RUTA_PERSISTENTE), name="imagenes-productos")
```

`StaticFiles` permite atender GET de esos archivos. Una imagen pública se carga
desde su URL sin usar el endpoint de subida. Esto no otorga permiso para escribir.

El navegador del segundo equipo no debe recibir URLs con localhost del equipo
servidor. Con el proxy actual, se puede exponer la dirección del archivo como
`/api/media/productos/<uuid>.webp` al frontend; Vite reenvía `/api` al backend.
En producción debe existir el mismo proxy o una URL pública de almacenamiento.
Si la base conserva `/media/...`, un adaptador de URL debe resolverla contra la
base de la API antes de entregarla a `<img>`; no se debe usar la ruta interna de disco.

Las interfaces de categoría, producto, carrito y detalles ya utilizan el componente
`Imagen` con `imagen_url` adaptada a `imagen`. Cuando exista una URL accesible,
todos los clientes consultarán esa misma referencia. Ahora se conserva el
comportamiento de imágenes existentes, sin añadir el endpoint ni almacenamiento.

## Revisión

No se añaden bibliotecas ni migraciones. Se revisó con FastAPI, PostgreSQL aislado
y Chromium: 403 para clientes en las seis escrituras; altas, edición, baja lógica
y reactivación de trabajador/administrador; conservación de imágenes y del
historial, stock reservado y referencia manual; errores inline y recarga de
catálogo. Informes se revisa con filtros, scroll y tamaños de escritorio y móvil,
sin solicitar PDFs. No se modificó la base de datos del usuario.
