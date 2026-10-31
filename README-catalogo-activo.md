# Catálogo activo y eliminación de categorías

## Comportamiento

- Cliente, trabajador y administrador cargan únicamente categorías activas.
- Los listados de productos, incluido `/lecturas/productos`, cargan solo productos
  activos cuya categoría también esté activa. El filtro se aplica antes de paginar.
- Los GET por ID de categorías/productos inactivos devuelven 404. Un producto de
  categoría inactiva tampoco se presenta como detalle del catálogo.
- Los registros anteriores permanecen en la base de datos. No se eliminan datos
  históricos de pedidos o carrito como parte de este filtro del catálogo.

## Bloqueo de baja

La categoría solo se puede eliminar desde el personal si no tiene ningún producto
asociado, incluidos los inactivos. La interfaz recibe y muestra:

> No se puede eliminar la categoría porque tiene productos asociados, incluidos productos inactivos.

La categoría permanece activa y el usuario continúa en la misma pantalla.
Una categoría vacía conserva la baja lógica existente. No se borra físicamente.

## Responsabilidades

- `domain/policies/eliminacion_categoria.py`: regla de negocio.
- Puerto `CategoriaRepository.tiene_productos`: consulta de existencia sin acoplar
  la aplicación a SQLAlchemy.
- Caso de uso `categoria_useCases/Eliminar.py`: autorización, existencia y validación.
- Repositorio PostgreSQL: consulta todos los productos y repite la validación bajo
  bloqueo de la categoría antes de confirmar la baja.
- Lecturas y repositorios de catálogo: visibilidad por estado para todos los roles.
- Casos de uso de consulta por ID: impedir presentar detalles desactivados; el
  producto comprueba su categoría mediante el puerto correspondiente.

No se requiere otra migración para estas reglas. El rediseño y los iconos SVG
incluidos en esta misma entrega sí requieren la revisión `f1a8c394b620`, descrita
en [Diseño petróleo e iconos](README-diseno-petroleo-e-iconos.md).

Se comprobó con PostgreSQL aislado, API y navegador: filtros en los tres roles,
404 de detalles inactivos, rechazo de baja con productos activos o inactivos,
baja de categoría vacía y mensaje visible sin salir del detalle. Lint y build correctos.
