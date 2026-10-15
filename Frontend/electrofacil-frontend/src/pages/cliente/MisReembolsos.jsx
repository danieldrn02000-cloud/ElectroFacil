
import { ListaOperaciones } from "../../componentes/componentes.jsx";
export default function MisReembolsos(props) {
return (
    <>
        <h1>Mis reembolsos</h1>
        <ListaOperaciones {...props} items={props.reembolsos} reembolso={true} />
    </>
);
}
