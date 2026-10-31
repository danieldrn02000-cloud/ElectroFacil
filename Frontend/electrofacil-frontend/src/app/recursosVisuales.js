// Vite incorpora los archivos cuando se añadan, sin exigir imágenes ficticias para compilar.
const imagenes = import.meta.glob("../assets/imagenes/imagen*.png", {
  eager: true,
  query: "?url",
  import: "default",
});
const iconos = import.meta.glob("../assets/icons/*.svg", {
  eager: true,
  query: "?url",
  import: "default",
});
export const imagenesAcceso = Object.fromEntries(
  [1, 2, 3, 4, 5].map((numero) => [
    numero,
    imagenes[`../assets/imagenes/imagen${numero}.png`],
  ]),
);
const nombres = {
  Pedidos: ["Pedidos"],
  Inventario: ["Inventario"],
  Reembolsos: ["Reembolsos"],
  Usuarios: ["AdministrarUsuarios", "Usuarios"],
  EventosPago: ["Pagos"],
  Notificaciones: [
    "HistorialDeNotificaciones",
    "HistorialNotificaciones",
    "Notificaciones",
  ],
  Principal: ["VerCategorias", "Categorias"],
  Sugerencias: ["VerHistorialDeSugerencias", "Sugerencias"],
};
export function iconoPanel(pagina) {
  return (nombres[pagina] ?? [])
    .map((nombre) => iconos[`../assets/icons/icono${nombre}.svg`])
    .find(Boolean);
}
