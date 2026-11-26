# Imágenes en Cloudinary y ajustes de interfaz

Las nuevas fotos de producto, los iconos SVG de categorías y los documentos técnicos PDF se suben desde FastAPI con el SDK oficial de Cloudinary. PostgreSQL conserva la URL HTTPS resultante y React la usa directamente. Los botones existentes de añadir y sustituir archivos utilizan el mismo flujo, con permisos de personal.

## Configuración del backend

Desde la raíz del proyecto, con el entorno virtual de Python activado:

```sh
python -m pip install -r Backend/requirements.txt
```

Para instalar únicamente la nueva dependencia: `python -m pip install cloudinary==1.47.0`.

En Cloudinary, crea tu cuenta/product environment y consulta Cloud Name, API Key y API Secret en la configuración de API Keys. En `Backend/.env`, o en las variables de tu servicio de backend, configura:

```dotenv
CLOUDINARY_CLOUD_NAME=tu_cloud_name
CLOUDINARY_API_KEY=tu_api_key
CLOUDINARY_API_SECRET=tu_api_secret
CLOUDINARY_FOLDER=electrofacil
```

También se acepta `CLOUDINARY_URL=cloudinary://API_KEY:API_SECRET@CLOUD_NAME` en lugar de las tres primeras variables. Si usas las variables separadas, configura las tres. Reinicia el backend después de cambiarlas. Las credenciales son privadas: no las pongas en React, ni uses `VITE_`, ni versiones tu `.env`. La subida es firmada desde el servidor, sin necesitar un upload preset público.

Las fotos se guardan como WebP en `electrofacil/productos`; los iconos como SVG estáticos validados en `electrofacil/iconos`. Si Cloudinary restringe la entrega de SVG en tu cuenta, habilita la entrega de SVG en las opciones de seguridad del producto. Se conservan los límites actuales: 5 MB para fotos y 128 KB para iconos. No se admiten scripts ni recursos externos en SVG.

Los PDF usan la misma configuración y se suben a la ruta `electrofacil/documentos`. Se mantienen los límites de 10 MB y 1–500 páginas sin contraseña. Si tu cuenta restringe el acceso público a PDF, activa **Allow delivery of PDF and ZIP files** en la sección **Security** de Cloudinary y abre el enlace de una ficha de prueba.

Al sustituir un archivo, primero se sube el nuevo y se confirma su URL en PostgreSQL. Después se elimina el anterior si pertenece a este almacén de Cloudinary. Si falla la actualización de la BD, se intenta eliminar el nuevo. Los archivos locales anteriores siguen sirviéndose por `/media/` mientras estén presentes en el servidor o su volumen. La actualización no migra esos archivos.

La falta de configuración devuelve 503; un fallo de subida devuelve 502. Los logs del backend incluyen códigos `CLOUDINARY_CONFIGURACION_INCOMPLETA`, `CLOUDINARY_CONFIGURACION_INVALIDA`, `CLOUDINARY_SUBIDA_FALLIDA`, `CLOUDINARY_RESPUESTA_INVALIDA` o `CLOUDINARY_LIMPIEZA_FALLIDA`, sin credenciales. Si falla únicamente la limpieza después de guardar la nueva URL, la actualización sigue siendo válida.

## Interfaz

- El resumen del carrito tiene ayuda de pagos arriba a la derecha, accesible con teclado, cierre con ×/Escape/Entendido y devolución del foco al icono. El método seleccionado aparece en negritas. Abrir la ayuda no envía el formulario.
- En pedidos del personal sin filtro de estado: pendientes del más antiguo al más nuevo, listos del más nuevo al más antiguo, prórroga, finalizados/mostrador y cancelados. Los filtros y el orden del cliente conservan su comportamiento.
- Ambos detalles de reembolso muestran el registro del personal que aprobó o denegó y la fecha de revisión. Se reutilizan `revisado_por_id` y `revisado_en`; no se requiere migración. Los datos históricos sin revisor muestran «No registrado».

## Validación

Las pruebas de Cloudinary simulan el proveedor, sin subir archivos reales ni necesitar credenciales. Para verificar la integración con tu cuenta, configura las variables y sube/reemplaza una foto desde el catálogo; comprueba su URL y que aparezca en la biblioteca de Cloudinary.
