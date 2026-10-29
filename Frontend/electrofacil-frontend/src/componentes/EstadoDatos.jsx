// Mensajes de carga de datos: no son una comprobación adicional de autenticación.
export default function EstadoDatos({
  cargandoDatos,
  errorDatos,
  reintentarDatos,
}) {
  if (cargandoDatos) return <p role="status">Cargando datos...</p>;
  if (errorDatos)
    return (
      <div>
        <p role="alert">{errorDatos.message}</p>
        <button onClick={reintentarDatos}>Reintentar consulta</button>
      </div>
    );
  return null;
}
