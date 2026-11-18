// Convertir el resumen durable a mensajes ordenados; al volver, los pedidos nuevos se agrupan una vez.
//se utiliza en useAvisosPedidos.js para poder mostrar cada aviso agregado
export function mensajesPedidos(dato, desde, cliente) {
  //Recibe dato, desde y cliente
  //si dato no tiene nuevo retorna
  if (!dato.hay_nuevos) return [];

  if (cliente && Array.isArray(dato.avisos))
    return dato.avisos.filter(a => a.id > desde).sort((a,b) => a.id-b.id).map(a => ({
      id: `cliente-${a.tipo}:${a.id}`,
      texto: a.tipo === 'cancelado' ? `Tu pedido #${a.pedido_id} fue cancelado` : 'TU PEDIDO ESTA LISTO!',
      clase: 'aviso-pedidos',
      grupo: a.tipo === 'cancelado' ? 'pedido-cancelado' : 'pedido-listo',
      tono: a.tipo === 'cancelado' ? 'peligro' : 'exito',
    }));

  if (cliente)
    //si cliente es true retorna: si hasta_evento es mayor a desde se muestra el id, el texto del aviso
    return dato.hasta_evento > desde
      ? [
          {
            id: `cliente-listo:${dato.hasta_evento}`,
            texto: "TU PEDIDO ESTA LISTO!",
            clase: "aviso-pedidos",
            grupo: "pedido-listo",
            tono: "exito",
          },
        ]
      : [];

  //Si el arreglo es diferente a dato.avisos y si no es asi muestra o un nuevo pedido o hay nuevos pedidos
  if (!Array.isArray(dato.avisos))
    return dato.hasta_evento > desde
      ? [
          {
            id: `pedidos-resumen:${dato.hasta_evento}`,
            texto:
              dato.tipo === "nuevo"
                ? "HAY UN NUEVO PEDIDO"
                : "HAY NUEVOS PEDIDOS",
            clase: "aviso-pedidos",
          },
        ]
      : [];

  let agrupados = false;
  
  //se devuelve dato.avisos y se filtra por id, se orddena por mas reciente
  return dato.avisos
    .filter((a) => a.id > desde)
    .sort((a, b) => a.id - b.id)
    .flatMap((a) => {

      if (a.tipo === "nuevo" && dato.tipo !== "nuevo") {
        if (agrupados) return [];

        agrupados = true;
        return [
          {
            id: `pedido-evento:${a.id}`,
            texto: "HAY NUEVOS PEDIDOS",
            clase: "aviso-pedidos",
          },
        ];
      }
      //seccion para mostrar productos cancelados o reprogramados
      return [
        {
          id: `pedido-evento:${a.id}`,
          clase: "aviso-pedidos",
          tono: a.tipo === 'cancelado' ? 'peligro' : undefined,
          texto:
            a.tipo === "cancelado"
              ? `Pedido ${a.pedido_id} cancelado`
              : a.tipo === "reprogramado"
                ? `Pedido ${a.pedido_id} reprogramado`
                : "HAY UN NUEVO PEDIDO",
        },
      ];
    });
}
