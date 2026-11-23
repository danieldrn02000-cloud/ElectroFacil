# Informe semanal del personal

La pantalla `/Informes` consulta el informe al entrar, elegir otra semana o pulsar Actualizar informe. No añade tareas periódicas, sondeo del navegador ni informes generados en segundo plano. Sustituye el listado de archivos en esa pantalla; los endpoints antiguos de informes permanecen disponibles.

## Periodo y comparación

- La semana empieza el lunes y termina el domingo en `America/Mexico_City`.
- Por defecto la API determina la semana actual con su reloj. Elegir cualquier fecha de una semana selecciona su lunes.
- La semana del lunes 16 de noviembre incluye hasta el domingo 22. En la primera gráfica, entregas corresponde al lunes 16–viernes 20; realizados y cancelados incluyen los siete días.
- Los rangos SQL incluyen el inicio y excluyen el siguiente lunes a medianoche local. No se usa la zona horaria del navegador para agrupar eventos.
- Una semana en curso llega hasta la consulta y se identifica expresamente. La comparación utiliza la semana anterior completa, de lunes a domingo.
- Si la semana anterior no tuvo ventas, no se inventa un incremento del 100% ni se divide entre cero. Si ambas semanas tienen cero, se indica que no hubo cambio.

## Qué se cuenta

| Dato | Regla |
| --- | --- |
| Venta / pedido entregado | Pedido finalizado o de mostrador por su fecha `entregado_en`. Incluye ventas directas en mostrador. |
| Pedido realizado | Pedido por su fecha de creación, aunque después se entregue o cancele. No incluye intentos de checkout que no crearon pedido. |
| Cancelación | Pedido por su fecha de cancelación, aunque se haya creado antes de la semana elegida. |
| Ingresos | Total de los pedidos entregados. Son ingresos brutos; no descuentan reembolsos. |
| Ticket promedio | Ingresos de entregas entre cantidad de pedidos entregados. |
| Componentes entregados | Suma de cantidades en detalles activos de los pedidos entregados. |

No se sustituyen fechas de entrega ausentes por fechas de creación. Los movimientos históricos sin fecha de entrega no se estiman como ventas de un día arbitrario. Si hay entregas registradas en sábado/domingo, se incluyen en los totales y por categoría; una nota indica su cantidad, aunque la serie de entregas diaria solicitada muestre solo lunes–viernes.

Los ingresos se suman antes de unir detalles para evitar multiplicarlos. Por categoría se cuenta cada pedido una sola vez, aunque tenga varios productos de esa categoría. Un pedido con varias categorías aparece en todas ellas, por lo que la suma de los pedidos por categoría puede exceder el total general.

## Categorías y surtido

La gráfica incluye todas las categorías de la base, incluso las recién creadas y las que no tienen ventas. Las inactivas conservan su identificación para analizar ventas históricas. El orden es pedidos entregados descendente; en empate se usan unidades entregadas, pedidos realizados, nombre e ID.

Se añaden días con mayor actividad, horarios con más entregas, unidades vendidas y una tabla de cifras. La sugerencia de surtido considera primero categorías activas con demanda y productos agotados/escasos; después, su volumen de componentes entregados y solicitados. Las unidades solicitadas incluyen pedidos posteriormente cancelados. La sugerencia orienta una revisión de inventario; no calcula una compra automática ni predice ventas.

El inventario mostrado es el **actual**, incluso al consultar semanas anteriores. Los productos se agrupan por su categoría actual porque el detalle de pedido no guarda una fotografía histórica de la categoría. El estado escaso/agotado sigue la política existente, con productos activos y stock físico menos reservado.

## API y consultas

```http
GET /informes/semanal
GET /informes/semanal?semana=2026-11-18
```

Solo trabajador y administrador pueden consultar este endpoint. Un cliente recibe 403. Una semana futura se rechaza; el formato de fecha inválido devuelve 422. La respuesta usa `Cache-Control: no-store` y mantiene importes monetarios decimales como cadenas con centavos.

El backend usa seis agregaciones SQL: tres series de eventos para ambas semanas, categorías, existencias y horarios. No descarga el historial completo al navegador ni pagina ventas de cien en cien. Todas las consultas comparten una instantánea `REPEATABLE READ`. El frontend cancela la petición al cambiar de semana o salir para que una respuesta anterior no sustituya el periodo seleccionado.

Las gráficas están construidas con React y CSS, sin nuevas bibliotecas. Las categorías agregadas crecen verticalmente con la página. Las leyendas y valores permanecen disponibles sin depender del color o del ratón. Hay carga, error con reintento y semanas sin actividad.

## Migración

Desde `Backend`, con el entorno virtual activado, antes de arrancar la versión actualizada:

```bash
alembic upgrade head
```

La revisión `fa30d61529e4`, posterior a `f92b14c607de`, añade índices para creación, entrega y cancelación de pedidos. No modifica los datos ni las reglas comerciales. No requiere variables `.env` ni dependencias nuevas.

## Verificación

```bash
# Backend
python -m unittest discover -s tests -v

# Frontend/electrofacil-frontend
node --test tests/*.test.js
npm run build
npm run lint
```

`test_informe_semanal_postgres.py` utiliza la variable de pruebas `ELECTROFACIL_TEST_POSTGRES` y esquemas temporales: verifica agregaciones, más de cien pedidos, categorías nuevas, límites de fecha, acceso y migración. No debe señalar a producción. Las pruebas de interfaz con Chromium usan respuestas de prueba para revisar navegación, gráficas, ausencia de sondeo, recuperación de errores y tamaños de escritorio/móvil; no realizan ventas reales.
