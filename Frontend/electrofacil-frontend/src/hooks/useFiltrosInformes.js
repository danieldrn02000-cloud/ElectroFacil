import { useState } from "react";

// Reglas de selección del listado; visualizar el PDF será una operación independiente.
export function useFiltrosInformes(informes) {
  const [tipo, setTipo] = useState("");
  const [fecha, setFecha] = useState("");
  const [desde, setDesde] = useState("");
  const [hasta, setHasta] = useState("");
  const visibles = informes.filter((i) =>
    (!tipo || i.tipo === tipo) && (!fecha || i.fecha === fecha) &&
    (!desde || i.desde >= desde) && (!hasta || i.hasta <= hasta),
  );
  return { tipo, setTipo, fecha, setFecha, desde, setDesde, hasta, setHasta, visibles };
}
