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
                <p>Fecha de creación del pedido: {p.fecha}</p>
                <p>Pedido listo en: {p.listo}</p>
                <p>Límite de prórroga: {p.limite}</p>
                {personal && <p>Pedido entregado / cancelado en: {p.entregado}</p>}
            </div>

            <div>
                {!personal && <p>Pedido entregado / cancelado en: {p.entregado}</p>}
                <p>Estado del pedido: {p.estado}</p>
                <p>Estado del pago: {p.pago}</p>
                <p>Método de pago: {p.metodo}</p>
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
