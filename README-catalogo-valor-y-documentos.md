# Catálogo: tamaño de imágenes, valor técnico y documentos PDF

## Preparación en tu equipo

Con el entorno virtual activado, desde `Backend`:

```bash
python -m pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

La dependencia nueva es **pypdf 6.21.4**. Se utiliza para leer la estructura de
los PDF recibidos, en lugar de confiar únicamente en la extensión o el MIME.
`StaticFiles` y `python-multipart` ya formaban parte del flujo de imágenes.

La migración nueva `d2f6a9c84031`, posterior a `b7d91a2c4e60`, añade
`productos.valor VARCHAR(100) NULL`. Los productos existentes se conservan y su
valor inicial es NULL. Es necesario aplicarla antes de usar el backend actualizado.
No se modificaron las migraciones históricas ni la base de datos del usuario.

## Interfaz y navegación

- Panel de trabajador y administrador: «Ver categorías» lleva a Principal.
- Principal: el personal tiene «Añadir categoría», fuera del área desplazable.
- Categoría y listado general Productos: el personal tiene «Nuevo producto», que
  abre la página existente de alta. Editar/eliminar categoría se muestran únicamente
  cuando se está consultando una categoría concreta.
- Los clientes conservan la consulta de catálogo sin estos botones de gestión.

Las imágenes de tarjetas ocupan 160 px de alto. En el detalle ocupan 360 px,
reducidos a 260 px en pantallas de hasta 520 px. `object-fit: contain` permite que
tanto imágenes verticales como horizontales quepan completas en el mismo espacio,
sin deformarlas ni recortarlas. El espacio blanco restante es intencional.
La vista previa del formulario conserva sus 200 px de alto.

## Añadir y editar producto

- **Valor** es una característica técnica opcional de hasta 100 caracteres:
  «330 Ω», «10 µF» o «5 V». Se guarda en la BD y se presenta en el detalle.
- **Precio** sigue siendo el importe monetario. El `$` es un elemento visual fuera
  del input y no puede borrarse; el JSON envía solo el número.
- El stock de referencia se edita en unidades. En el alta se propone el 15% inicial redondeado hacia abajo; al editarlo manualmente deja de seguir los cambios del borrador de existencias. El porcentaje es informativo. Véase `README-abastecimiento-y-referencia.md`.
- La ayuda describe el umbral de venta en línea. El cálculo definitivo sigue en
  el backend. Este cambio no añade operaciones nuevas de carrito ni de pedidos.
- El documento técnico ahora se selecciona como archivo, en lugar de escribir una URL.
- Se puede consultar el documento existente al editar y desde el detalle de producto.

Las responsabilidades de presentación se separan en `PrecioProducto.jsx`,
`ExistenciasProducto.jsx` y `DocumentoProducto.jsx`, para mantener pequeño el formulario.
Los comentarios existentes en los archivos modificados se conservaron.

## Flujo del PDF

1. El formulario recoge un único archivo opcional en el campo `documento`.
2. El servicio guarda el producto y después sube imagen y PDF, si fueron seleccionados.
3. `POST /productos/{id}/documento` exige sesión vigente y rol trabajador o administrador.
   Recibe multipart y limita la lectura a 10 MB + 1 byte.
4. `GuardarDocumento` coordina la política de permisos, `ProductoRepository` y el
   puerto `AlmacenDocumentos`. No depende de FastAPI, PostgreSQL ni pypdf.
5. `DocumentosLocales` comprueba contenido y estructura. Acepta PDF de hasta **10 MB**,
   sin contraseña y de **1 a 500 páginas** con dimensiones válidas.
6. Se guarda con nombre UUID en `Backend/media/documentos`. Si la carpeta ya existe
   se reutiliza; no se borra ni se reemplaza su contenido al arrancar.
7. El repositorio bloquea la fila y actualiza únicamente `doc_tecnico_url`. Tras el
   commit se elimina el archivo anterior. Si falla la BD, se elimina el nuevo.
8. `StaticFiles` sirve `/media/documentos/<uuid>.pdf`. El cliente usa el mismo proxy
   `/api` de las imágenes y abre el documento en otra pestaña.

Se puede configurar una carpeta persistente distinta mediante `PRODUCT_DOCUMENT_DIR`;
ver `Backend/.env.example`. No se utilizan nombres originales como rutas.
El PDF se conserva en su formato original; la comprobación de estructura no es una
desinfección ni una conversión del documento. No se aceptan referencias arbitrarias
mediante el JSON de edición: el endpoint de archivo genera la referencia.

Cada producto mantiene un solo PDF. Si no se selecciona otro, se conserva el actual.
Una sustitución cambia la URL, evitando una copia antigua en caché. Solo se eliminan
archivos UUID pertenecientes a `/media/documentos`, nunca URLs externas o archivos ajenos.
Las carpetas de media permanecen fuera de Git y deben conservarse en almacenamiento
persistente, con respaldos, en el equipo o servidor donde corre el backend.

Si un archivo falla después de guardar el producto, el formulario informa del resultado
parcial y permite reintentar sin duplicar el producto. Los archivos que ya se guardaron
pueden volver a enviarse en ese reintento; se sustituyen sus referencias, sin formar galerías.
Si se sale o recarga después de un fallo parcial, abrir el producto creado desde Inventario.
Una limpieza de disco fallida se registra en el log y puede requerir retirar el archivo
sobrante manualmente. El disco y PostgreSQL no tienen una transacción compartida.

El límite de la aplicación se aplica al archivo leído; el parser puede haber recibido
antes el cuerpo multipart. En producción, configurar también el límite de petición
en el proxy web. Las lecturas de documentos del catálogo son públicas; las subidas
siempre requieren personal autenticado.

## Verificación realizada

Se comprobó con PostgreSQL aislado, FastAPI y navegador:

- Upgrade/downgrade/upgrade de la nueva revisión desde `b7d91a2c4e60`, conservando un producto.
- Guardado, edición y limpieza del valor técnico opcional.
- 401 sin sesión y 403 como cliente en la subida; éxito para trabajador y administrador.
- Rechazo de PDF falso, dañado, cifrado, vacío, de demasiadas páginas y superior a 10 MB.
- Lectura pública, sustitución y conservación del PDF al editar sin seleccionar otro.
- Alta con imagen y PDF, incluido reintento tras un fallo de subida sin duplicar productos.
- Botones por rol, `$` fijo y cálculo de referencia.
- Imágenes verticales/horizontales y anchos 390, 768 y 1280 px sin desbordamiento horizontal.

No se añadieron suites de pruebas al repositorio ni se hicieron commits o push.
