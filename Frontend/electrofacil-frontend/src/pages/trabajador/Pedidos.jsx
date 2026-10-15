import { useState } from "react";
import { Filtros, ListaOperaciones } from "../../componentes/componentes.jsx";

export default function Pedidos(props) {
    const [fecha, setFecha] = useState("");
    const [estado, setEstado] = useState("");

    const items = props.pedidos.filter(
        (p) => (!fecha || p.fecha === fecha) && (!estado || p.estado === estado),
    );

    return (
        <>
            <Filtros
                titulo="Pedidos"
                fecha={fecha}
                estado={estado}
                setFecha={setFecha}
                setEstado={setEstado}
            />
            <ListaOperaciones {...props} items={items} personal reembolso={false} />
        </>
    );
}
