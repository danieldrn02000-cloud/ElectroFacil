import React, { useState } from "react";
import { Filtros, ListaOperaciones } from "../../componentes/componentes.jsx";
export default function Reembolsos(props) {
    const [fecha, setFecha] = useState("");
    const [estado, setEstado] = useState("");
    
    const items = props.reembolsos.filter(
        (p) => (!fecha || p.fecha === fecha) && (!estado || p.estado === estado),
    );
    return (
        <section className="interfaz">
        <Filtros
            titulo="Reembolsos"
            fecha={fecha}
            estado={estado}
            setFecha={setFecha}
            setEstado={setEstado}
            estados={["solicitado", "aceptado", "rechazado", "procesando", "completado", "requiere_revision"]}
        />
        <ListaOperaciones {...props} items={items} personal reembolso={true} />
        </section>
    );
}
