import Boton from "../../componentes/Boton.jsx";
import HistorialPedido from "../../componentes/HistorialPedido.jsx";

import { Lineas } from "../../componentes/componentes.jsx";
export default function DetallePedido({
    seleccion: p,
    accion,
    navegar,
    personal = false,
}) {
return (
    <>
        {personal && <h1>Pedido #{p.id}</h1>}
        <div className={`dos-columnas ${personal ? "pedido-resumen-personal" : ""}`}>
            <div>
                {!personal && <h1>Pedido #{p.id}</h1>}
                <p> <strong>Fecha de creación del pedido:</strong> {p.fecha}</p>
                <p> <strong>Pedido listo en:</strong> {p.listo}</p>
                <p> <strong>Límite de prórroga:</strong> {p.limite}</p>
                {personal  && <p> <strong>Pedido {p.estado === "finalizado" ? "entregado en: " : p.estado === "cancelado" ? "cancelado en: " : ""}</strong>{p.entregado}</p>}
            </div>

            <div>
                {!personal && <p> <strong>Pedido {p.estado === "finalizado" ? "entregado en: " : p.estado === "cancelado" ? "cancelado en: " : ""}{p.entregado}</strong></p>}
                <p> <strong>Estado del pedido:</strong> {p.estado}</p>
                <p> <strong>Estado del pago:</strong> {p.pago}</p>
                <p> <strong>Método de pago:</strong> {p.metodo}</p>

                {personal && !["finalizado", "cancelado"].includes(p.estado) && (
                    <Boton
                    className="pedido-marcar"
                    onClick={() =>
                        p.estado === "listo"
                        ? navegar("FinalizarPedido", p)
                        : accion("pedido-listo", p)
                    }
                    >
                        Marcar Como {p.estado === "listo" ? "Entregado" : "Listo"}
                    </Boton>
                )}
            </div>

        </div>
        <Lineas
            className={personal ? "lineas-pedido-personal" : ""}
            detalles={p.detalles}
            textoAccion={personal ? (["finalizado", "cancelado"].includes(p.estado) ? null : "Marcar Como Listo") : "Solicitar reembolso"}
            accion={(d) =>
                accion(
                    personal ? "detalle-listo" : "solicitar-reembolso",
                    { pedido: p, detalle: d },
                )
            }
        />
        <HistorialPedido eventos={p.historial} />
    </>
);
}
