# Títulos, sesiones por rol y actualización de contraseña

## Presentación

El marco compartido `Acceso` recibe un `titulo` opcional. Registro e inicio de
sesión lo utilizan para mostrar sus encabezados, con el mismo eje horizontal,
altura inicial y separación respecto a los campos. Los estilos están en
`src/styles/acceso.css`; no se añadieron bibliotecas de interfaz.

## Roles y tipos de sesión

| Rol autenticado | Sesión normal | Duración |
| --- | --- | --- |
| cliente | cliente | 30 días |
| trabajador | personal | 8 horas |
| administrador | personal | 8 horas |
| cualquiera, al marcar temporal | temporal | 15 minutos desde la última actividad válida |

El formulario ya no decide el rol a partir de la URL ni obliga al personal a
marcar temporal. Si no se marca, el cliente HTTP omite `tipo_sesion` en el JSON.
`IniciarSesionRequest` acepta su ausencia y el caso de uso lo determina después
de verificar las credenciales. Una elección explícita de temporal se admite para
los tres roles. Se conserva la validación de tipos explícitos incompatibles.

`ActualizarActividad` modifica `ultima_actividad_en` y renueva `expira_en` a
15 minutos desde esa actividad únicamente para las sesiones temporales que
siguen vigentes. Las sesiones normales conservan su vencimiento fijo.
Se conservan sin modificaciones ese archivo y `OpcionSesionTemporal.jsx`, que
ya describían correctamente la regla de inactividad. Las reglas corresponden al caso
de uso; el router sigue ocupándose únicamente de HTTP y cookies, y el repositorio
de la persistencia. El cambio de duración se aplica a las sesiones nuevas.

## Contraseñas en Actualizar

Se conserva el nombre de entrada actual `password_hash` por compatibilidad,
aunque su contenido de entrada es la contraseña original. La regla es:

- Campo ausente: mantener exactamente el hash almacenado.
- Campo presente con texto válido: generar Argon2 y guardar el nuevo hash.
- Campo presente con null o texto vacío: rechazar la actualización.

El router ya utiliza `model_dump(exclude_unset=True)`, por lo que distingue un
campo omitido de uno enviado explícitamente. No debe quitarse esa opción.
La comprobación de pertenencia debe hacerse sobre `cambios`, no sobre `datos`,
porque `datos` incluye también los campos recuperados de la base.

Argon2 es un hash, no cifrado reversible. Su sal aleatoria hace que calcular
dos hashes de la misma contraseña produzca cadenas distintas; ambas pueden
verificar correctamente. El fallo anterior era volver a hashear el hash ya
guardado al modificar otro dato, lo que impedía verificar la contraseña original.

## Bloqueo histórico de Alembic

La revisión `30a628d14021` crea `usuarios.estado` como BOOLEAN con default true.
La siguiente, `656cbeaa8c05`, intenta crear esta restricción:

```sql
CHECK (estado IN ('activo', 'suspendido', 'baja'))
```

PostgreSQL intenta interpretar esos textos como booleanos y falla con
`invalid input syntax for type boolean: "activo"`. No es un bloqueo de tablas
ni una dependencia que falte: el historial no contiene la conversión necesaria
entre los dos esquemas. Cambiar solo el modelo SQLAlchemy no cambia la base.

### Solución propuesta, todavía no aplicada

Primero hay que revisar la versión y el tipo real en cada base:

```bash
alembic current
alembic history
```

```sql
SELECT data_type, column_default
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name = 'usuarios'
  AND column_name = 'estado';
```

Para una base que está recorriendo el historial original, antes de crear el
CHECK debe convertirse el campo y su default. Un ejemplo de las operaciones
faltantes es:

```python
# Propuesta para revisar; no se añadió a los archivos de migración.
op.alter_column('usuarios', 'estado', server_default=None)
op.alter_column(
    'usuarios',
    'estado',
    existing_type=sa.Boolean(),
    type_=sa.String(length=20),
    postgresql_using="CASE WHEN estado THEN 'activo' ELSE 'suspendido' END",
)
op.alter_column('usuarios', 'estado', server_default=sa.text("'activo'"))
op.create_check_constraint(
    'ck_usuarios_estado', 'usuarios',
    "estado IN ('activo', 'suspendido', 'baja')",
)
```

El mapeo propuesto de false a suspendido debe confirmarse según el significado
de los datos antiguos. Si false significaba baja, el mapeo debe reflejarlo.
También debe prepararse el downgrade: al volver a booleanos se pierde la
distinción entre suspendido y baja.

Si estas revisiones aún no están desplegadas, puede corregirse de forma
controlada la revisión defectuosa y verificar toda la cadena sobre una base
desechable. Si hay bases existentes con el esquema cambiado o las revisiones
marcadas, hay que diseñar una reparación compatible con sus estados reales y
resolver también el recorrido desde una base vacía. Una revisión nueva al final
no soluciona por sí sola un error que impide llegar a ella.

No se recomienda borrar datos ni usar `alembic stamp head` como arreglo:
stamp cambia el registro de versión, pero no transforma las tablas. No se
modificaron migraciones como parte de estos cambios. Resolver este primer error
tampoco demuestra que el resto del historial completo sea correcto.

## Verificación realizada

Se comprobó en navegador el inicio de sesión normal y temporal de los tres
roles, contra FastAPI y PostgreSQL aislado. Se verificaron las duraciones
iniciales almacenadas. La renovación temporal conserva la implementación previa;
esta revisión no vuelve a validar el flujo completo de actividad autenticada.
Por HTTP y consulta de base se comprobó que un cambio de nombre conserva el
hash, una contraseña nueva permite el login y la anterior deja de funcionar,
y null/vacío se rechazan sin alterar el hash. Lint y compilación del frontend
pasaron. La base de revisión utiliza las tablas creadas desde modelos y no
valida el historial de migraciones. No se añadieron dependencias ni suites de
pruebas; se reutilizaron Chromium y Playwright disponibles.
