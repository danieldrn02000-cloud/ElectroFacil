function clave(identidad) {
  return `electrofacil:avisos-mostrados:${identidad}`;
}

function leer(identidad) {
  try {
    return new Set(JSON.parse(localStorage.getItem(clave(identidad)) ?? '[]'));
  } catch {
    return new Set();
  }
}

export function avisoYaMostrado(identidad, aviso) {
  if (aviso.clase !== 'aviso-pedidos') return false;
  const vistos = leer(identidad);
  return (aviso.idsAgrupados ?? [aviso.id]).every((id) => vistos.has(id));
}

export function guardarAvisoMostrado(identidad, aviso) {
  if (aviso.clase !== 'aviso-pedidos') return;
  const vistos = leer(identidad);
  for (const id of aviso.idsAgrupados ?? [aviso.id]) vistos.add(id);
  try {
    localStorage.setItem(clave(identidad), JSON.stringify([...vistos]));
  } catch {
    // Si el navegador bloquea el almacenamiento, la cola en memoria sigue funcionando.
  }
}
