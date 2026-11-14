// Los avisos conservan el orden de creación y una identidad estable al reconectar.
export function mensajesReembolsos(dato, desde) {
  if (!dato.hay_nuevos || !Array.isArray(dato.avisos)) return [];
  return dato.avisos.filter(a => a.id > desde).sort((a, b) => a.id - b.id).map(a => ({
    id: `reembolso-evento:${a.id}`, grupo: 'reembolsos', clase: 'aviso-pedidos',
    texto: `HAY UNA NUEVA SOLICITUD DE REEMBOLSO #${a.reembolso_id}`,
  }));
}
