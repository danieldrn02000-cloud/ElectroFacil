
import { ListaOperaciones } from "../../componentes/componentes.jsx";
export default function MisPedidos(props) {
    return (
        <>
        {/*...Carga la lista de operaciones
        Se utiliza ...props para reunir en un objeto las propiedades que no se mencionaron por separado 
        Luego se expandirán al llamar a la instancia de lista de operaciones
        */}
        <h1>Mis pedidos</h1>
            <ListaOperaciones {...props} items={props.pedidos} reembolso={false} />
        </>
    );
}
