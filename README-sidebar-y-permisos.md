# Sidebar y ubicación de permisos

> La explicación de permisos de este documento corresponde al estado anterior.
> Las escrituras de catálogo ya se protegen por rol; consulta
> [README-gestion-catalogo-e-informes.md](./README-gestion-catalogo-e-informes.md).

## Cambios de interfaz

La sidebar limita su alto al espacio de la ventana y conserva el acceso a Mi
sesión fuera de la lista desplazable. Las categorías se presentan desde arriba,
en filas con borde negro, texto normal de izquierda a derecha alineado a la
izquierda y ajuste de línea para nombres extensos. La lista admite scroll con
ratón y teclado. El botón Mi sesión pasa de 90 px mínimos a 48 px, con texto
centrado, sin crecer para ocupar el espacio disponible.

`SideBar.jsx` contiene sus botones, navegación y nombres accesibles.
`styles/estilos.css` contiene las reglas de sidebar; se retira de
`styles/interfaces.css` el límite anterior que competía con esas reglas.
No cambia la consulta de categorías ni se crean nombres de ejemplo en la app.

## Dónde administrar permisos del backend

Actualmente existen dos controles diferentes:

- `Backend/app/adapters/inbound/api/dependencias/sesion.py`: `requerir_sesion`
  comprueba token, vencimiento, revocación y usuario activo mediante el caso de
  uso. Exigir sesión no equivale a exigir un rol de trabajador.
- `Backend/app/application/use_cases/consultas/ListarDatos.py`: decide qué
  recursos GET puede leer cada rol. El repositorio de esas lecturas restringe
  también la propiedad de pedidos, carrito, pagos, etc.

Los routers heredados de catálogo se incluyen desde `Backend/app/main.py` con
`Depends(requerir_sesion)`. Eso autentica al usuario, pero sus POST/PATCH/DELETE
de productos y categorías todavía no exigen personal. Ocultar sus botones en
React no impide invocar esos endpoints desde otra herramienta.

Para administrar esa autorización respetando la arquitectura:

1. Definir una política de acciones y roles en el dominio, por ejemplo en un
   futuro `domain/policies/permisos.py`: cliente no puede crear, editar o eliminar
   catálogo; trabajador y administrador sí.
2. Invocar la política desde los casos de uso de escritura usando la identidad
   autenticada. El rol no debe venir del cuerpo enviado por el navegador.
3. Añadir una dependencia HTTP reutilizable, por ejemplo `requerir_personal`,
   que use esa autorización y devuelva 403 si la identidad no tiene permiso.
4. Exigirla en los métodos de escritura de
   `adapters/inbound/api/routes/catalogo/producto_router.py` y
   `adapters/inbound/api/routes/catalogo/categoria_router.py`, conservando las
   lecturas permitidas al cliente.

El decorador tendría esta forma después de implementar esa dependencia:

```python
@router.post("/", status_code=201, dependencies=[Depends(requerir_personal)])
```

401 significa que falta una sesión válida; 403 significa que existe sesión pero
falta permiso. El frontend ya distingue ambos: un 403 no debe cerrar la sesión.
Este cambio de sidebar documenta esos puntos; no implementa nuevas reglas de
autorización ni modifica los endpoints del backend.

## Revisión

Lint y compilación correctos. Revisión en Chromium a 1157 y 390 px de ancho,
con 45 categorías y un nombre extenso: scroll con teclado, botón de 48 px visible,
bordes, alineación, plegado y navegación a categoría y Mi sesión correctos.
Los registros de revisión se suministraron solo al navegador, sin modificar la base.
