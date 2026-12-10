ElectroFácil es un prototipo de sistema web desarrollado para la gestión de pedidos e inventario para la tienda de 
electrónica del CETI Colomos y su comunidad de alumnos.

En este sistema se puede explorar el catálogo de la tienda en tiempo real y en todo momento. Permite a los alumnos 
crear pedidos en línea y recogerlos en tienda.

ElectroFácil nace de tres principales problemáticas que yo personalmente, como muchos estudiantes del plantel, experimentamos
a lo largo de la carrera:
- Desconocimiento del catálogo completo
- Filas largas
- Servicio lento

Con ElectroFácil se pretende eliminar o disminuir lo máximo posible estos problemas, brindandoles a los alumnos tiempo muy
valioso para lo que realmente es importante, la realización de prácticas electrónicas en tiempo y forma.

DESARROLLO:
TECNOLOGÍAS:
Para frontend:
- JavaScript como lenguaje base.
- React para los componentes visuales del sistema.
- Node.JS como entorno de ejecución.

Para Backend:
- Python como lenguaje base.
- FastAPI como framwework utilizado
- PostgreSQL como motor de base de datos utilizado.
- SQLAlchemy como ORM para la comunicación con la base de datos.
- Alembic para realizar migraciones a la BD.

ARQUITECTURAS:
Se utilizó la filosofía de construcción de responsabilidades separadas, es decir que cada
archivo realiza una tarea y procura no mezclar tareas de otros tipos diferentes.
Para el frontend se utilizó la arquitectura SPA que brinda React, separando los módulos de páginas, componentes visuales,
utils, hooks, styles y servicios.
Por su parte, el backend sigue una arquitectura hexagonal, separando los módulos de dominio, aplicación, infraestructura y
adaptadores.

SERVICIOS EXTERNOS:
- Resend para el envío de correos para el envío de códigos para el reestablecimiento de contraseñas y recordatorios de pedidos.
- MercadoPago como pasarela de pagos en línea.
- Cloudinary para el almacenamiento externo de imágenes y documentos técnicos. 

DESPLIEGUE:
Tanto la base de datos como el backend y frontend se desplegaron en Railway y son accesibles de manera pública con la URL:
electrofacil/electro-facil.com.






