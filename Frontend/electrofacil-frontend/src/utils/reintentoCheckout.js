// Solo repetir automáticamente fallos transitorios; una discrepancia financiera necesita revisión.
export function esFalloTemporalCheckout(error) {
  if (typeof error.diagnostico?.reintentable === 'boolean') return error.diagnostico.reintentable;
  return !error.status || [408,429,503,504].includes(error.status);
}
