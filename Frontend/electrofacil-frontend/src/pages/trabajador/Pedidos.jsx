import { useState } from "react";
import { Filtros, ListaOperaciones } from "../../componentes/componentes.jsx";

export default function Pedidos(props) {
    const [fecha, setFecha] = useState("");
    const [estado, setEstado] = useState("");
    const [franja, setFranja] = useState("");
    const franjas = [...new Set(props.pedidos.map((p) => p.franja).filter(Boolean))];

    const items = props.pedidos.filter(
        (p) => (!fecha || p.fecha === fecha) && (!estado || p.estado === estado) && (!franja || p.franja === franja),
    );

    return (
        <section className="interfaz">
            <Filtros
                titulo="Pedidos"
                estados={["pendiente", "listo", "prorroga", "finalizado", "cancelado"]}
                fecha={fecha}
                estado={estado}
                setFecha={setFecha}
                setEstado={setEstado}
                franja={franja} setFranja={setFranja} franjas={franjas}
            />
            <ListaOperaciones {...props} items={items} personal reembolso={false} />
        </section>
    );
}
