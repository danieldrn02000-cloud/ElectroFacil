// Enlaces desconocidos o detalles sin datos: conservar la URL sin provocar errores.
export default function PaginaNoDisponible() {
  return (
    <section>
      <h1>Página o elemento no disponible</h1>
      <p>Revisa la dirección o utiliza el historial del navegador para volver.</p>
    </section>
  );
}
