import { formatearFecha } from "../../utils/formatearFecha.js";

export default function RevisionReembolso({ solicitud }) {
  if (!["aprobado", "denegado"].includes(solicitud.estado)) return null;
  return (
    <>
      <p>
        <b>{solicitud.estado === "aprobado" ? "Aprobado" : "Denegado"} por (registro): </b>
        {solicitud.revisado_por_id ?? "No registrado"}
      </p>
      {solicitud.revisado_en && (
        <p><b>Revisado en: </b>{formatearFecha(solicitud.revisado_en)}</p>
      )}
    </>
  );
}
