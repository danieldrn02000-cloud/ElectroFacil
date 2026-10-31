# Skeletons y spinners de carga

## Qué se muestra

`componentes/carga/SkeletonPagina.jsx` presenta bloques de espera según la pantalla:
categorías, tarjetas de productos, listas, detalles, formularios y perfil.
`EstadoDatos` recibe la página desde App para elegir la distribución.
`EstadoCategorias` reutiliza una versión compacta dentro de la sidebar.
MiSesion y el historial de sugerencias usan también el componente en sus consultas propias.

Los skeletons dependen de los estados reales de las peticiones. Al resolverlas se
muestran los datos, la lista vacía o el error correspondiente. No se introducen
retrasos ni datos ficticios. Se conserva la recuperación de sesión en segundo plano.

## Botones

`Boton.jsx` añade un spinner decorativo a la izquierda mientras su acción devuelve
una promesa pendiente. Los formularios pasan `cargando={enviando}` al botón de
envío; la búsqueda pasa su estado `buscando`. Se conservan los textos de carga y
colores existentes, y se impiden clics adicionales durante la operación.

Una acción de navegación inmediata no muestra un spinner artificial.
Los botones deshabilitados por otra razón, por ejemplo bloqueo de intentos de
login, tampoco muestran un spinner si no están enviando datos.

## Estilos y accesibilidad

`styles/carga.css` contiene la geometría responsive y las animaciones CSS:
un pulso suave para los bloques y rotación para el spinner. No hay dependencias
nuevas. `@keyframes` define esas animaciones sin temporizadores JavaScript.

Los bloques tienen un estado de carga accesible; su geometría se oculta a lectores
de pantalla. El spinner usa `aria-hidden`, mientras el botón informa `aria-busy`.
`prefers-reduced-motion` desactiva ambas animaciones cuando el usuario lo solicita
en su sistema, conservando visibles los indicadores estáticos.

## Verificación

Lint y build, y revisión en navegador de las transiciones carga → datos/error,
reintentos, spinners de formulario/búsqueda/promesas, perfiles y tamaños móviles.
Sin cambios de backend, migraciones, commit ni push.
