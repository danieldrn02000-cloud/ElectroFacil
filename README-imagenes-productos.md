# Imágenes de productos

> Este documento describe el almacenamiento local anterior. Para las nuevas subidas
> de fotos e iconos y la configuración vigente, consulta
> [Imágenes en Cloudinary](README-cloudinary-y-ayuda-pagos.md).

La ampliación con documentos técnicos PDF, valor técnico y dimensiones fijas de
interfaz se explica en [Catálogo: valor y documentos](README-catalogo-valor-y-documentos.md).

Cada producto tiene una sola imagen, representada por `productos.imagen_url`.
La imagen es opcional. Seleccionar otro archivo y guardar sustituye la imagen;
guardar sin seleccionar un archivo conserva la actual. No hay galería ni selección múltiple.

## Instalación y arranque

Con el entorno virtual del backend activado, desde `Backend`:

```bash
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Las dos dependencias nuevas también pueden instalarse directamente:

```bash
python -m pip install python-multipart==0.0.32 Pillow==12.3.0
```

- `python-multipart` permite a FastAPI recibir archivos mediante formularios multipart.
- `Pillow` abre y verifica el contenido real de la imagen y genera un WebP nuevo.
- `StaticFiles` ya forma parte de Starlette, instalada con FastAPI y declarada en
  los requisitos. Se importa con `from fastapi.staticfiles import StaticFiles`;
  no se instala un paquete independiente llamado StaticFiles.

`requirements.txt` se dejó en UTF-8 para que sus dependencias sean legibles en Git.
Se conservaron las versiones anteriores y se añadieron las dos nuevas.
Reiniciar el backend después de instalarlas. No se necesita una migración:
`imagen_url` ya existe en la tabla de productos.

## Flujo y responsabilidades

1. `ImagenProducto.jsx` muestra un selector de un único archivo y su vista previa.
   Las URLs `blob:` son temporales y se liberan al cambiar la selección o salir.
2. `validarCatalogo.js` comprueba tamaño y MIME en el frontend para avisar pronto.
   Esta comprobación no sustituye la validación del backend.
3. `services/catalogo.js` guarda primero los campos JSON del producto y después,
   si se eligió un archivo, llama al endpoint de imagen con `FormData`.
4. `clienteHttp.js` conserva las cookies y el manejo de 401. Para `FormData` deja
   que el navegador genere `Content-Type: multipart/form-data` y su `boundary`.
5. `POST /productos/{id}/imagen` recibe un campo `imagen`, exige sesión vigente
   y rol trabajador o administrador y limita la lectura del archivo a 5 MB + 1 byte.
6. `GuardarImagen` comprueba de nuevo el permiso mediante la política de dominio y
   coordina los puertos de repositorio y almacenamiento. No importa FastAPI ni Pillow.
7. `ImagenesLocales` valida el contenido y guarda un archivo WebP con nombre UUID.
8. `actualizar_imagen` bloquea la fila y cambia únicamente `imagen_url`, en una
   transacción. Devuelve la referencia anterior para eliminar su archivo tras el commit.
9. `StaticFiles` sirve la referencia pública `/media/productos/<uuid>.webp`.

El puerto `AlmacenImagenes` permite sustituir el disco local por otro almacenamiento
en el futuro sin cambiar el caso de uso. El repositorio sigue utilizando PostgreSQL.
La referencia no puede modificarse mediante el JSON de creación o edición:
se genera en el flujo de archivos, después de validarlos.

## Validación y sustitución

- Archivo de hasta **5 MB**; un exceso devuelve **413**.
- Contenido real JPEG, PNG o WebP. No basta con cambiar la extensión o el MIME.
- Se rechazan archivos vacíos, dañados, animados y de más de **20 millones de píxeles**.
- Se aplica la orientación EXIF, se limita la imagen a un cuadro de 2400 × 2400
  conservando su proporción y se convierte a WebP sin copiar los metadatos originales.
- La extensión y el nombre originales no se utilizan para construir rutas.
- La URL cambia en cada sustitución para evitar que el navegador muestre la copia antigua.
- Si falla la actualización en la base de datos, se elimina el archivo nuevo y se
  conserva la referencia anterior. El archivo anterior se elimina después del commit.
- Solo se eliminan referencias UUID pertenecientes a este almacenamiento; nunca
  URLs externas ni rutas arbitrarias.
- Si la limpieza del archivo anterior falla por un problema de disco, se registra
  en el log; el producto conserva su nueva imagen válida. Ese archivo sobrante
  puede requerir limpieza manual. Disco y PostgreSQL no comparten una transacción.

Los datos del producto y la imagen usan dos peticiones. Si el producto se guarda
pero falla la imagen, el formulario informa de ese resultado parcial, conserva el
archivo y recuerda el ID creado. Guardar otra vez actualiza ese producto y reintenta
la imagen sin crear un duplicado. Un rechazo de la imagen conserva la anterior.
Si se abandona o recarga el formulario después de un fallo parcial, se debe abrir
el producto ya creado desde Inventario para editarlo.

## Dónde se guardan y cómo se muestran

Por defecto: **`Backend/media/productos`**, creada automáticamente al arrancar.
La ruta se calcula desde el archivo de configuración, no desde el directorio de
la terminal. Opcionalmente se puede definir `PRODUCT_IMAGE_DIR` como ruta absoluta
en el entorno del backend; ver `Backend/.env.example`.

La carpeta está excluida de Git. Los archivos permanecen en el servidor donde corre
el backend y deben conservarse junto con los respaldos de las referencias de la BD.
En despliegues con contenedores o varios procesos/servidores, configurar un volumen
persistente compartido y un límite de tamaño de petición en el proxy web.
El límite de lectura de la aplicación no impide que el servidor reciba previamente
el cuerpo multipart completo.

La base de datos guarda, por ejemplo:

```text
/media/productos/0123456789abcdef0123456789abcdef.webp
```

`urlArchivo` usa la misma dirección base que las peticiones. En desarrollo se
convierte en `/api/media/productos/...`, y el proxy de Vite lo remite al backend.
Así funciona desde localhost y desde otra computadora de la red sin guardar
`localhost` en la base de datos. En producción, `/api` debe estar configurada en el
proxy del servidor, o `VITE_API_URL` debe apuntar al backend público.

El componente compartido `Imagen` resuelve esa referencia en las interfaces que
lo utilizan, incluidos productos, categorías, carrito y detalles de pedidos.
La lectura de imágenes del catálogo es pública; subirlas exige personal autenticado.

## Comprobación manual en Swagger

1. Iniciar sesión como trabajador o administrador desde el mismo host de Swagger,
   para que el navegador envíe la cookie `sesion`.
2. Crear un producto o consultar su ID.
3. Abrir `POST /productos/{id}/imagen`, seleccionar un archivo en `imagen` y ejecutar.
4. Comprobar el `imagen_url` devuelto y abrir esa ruta en el backend.
5. Repetir la subida con otra imagen: se cambia la referencia, se elimina el archivo
   anterior y sigue existiendo una sola imagen actual para el producto.
6. Editar el producto sin archivo desde la interfaz: se conserva la imagen.
7. Probar con un cliente: la subida devuelve 403; sin sesión devuelve 401.
8. Probar un archivo falso o demasiado grande: aparece el error y se conserva
   la imagen anterior.

No se hicieron commits ni push ni se añadieron suites de pruebas al repositorio.
