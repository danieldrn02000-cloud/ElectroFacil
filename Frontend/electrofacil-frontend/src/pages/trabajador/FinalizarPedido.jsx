import Boton from "../../componentes/Boton.jsx";
import { Campo } from "../../componentes/componentes.jsx";
export default function FinalizarPedido({ seleccion, accion }) {
return (
    <form
        className="formulario"
        onSubmit={(e) => {
            e.preventDefault();
            accion("entregar-pedido", {
            pedido: seleccion,
            ...Object.fromEntries(new FormData(e.currentTarget)),
            });
            e.currentTarget.reset();
        }}
    >
        <h1>Finalización de pedido</h1>
        <Boton type="button" onClick={() => accion("abrir-camara", seleccion)}>
            Abrir cámara para identificar el QR
        </Boton>
        <div className="dos-columnas">
            <Campo
                titulo="Alternativa, ingresa código de recolección"
                name="codigo"
                placeholder="Código"
            />
            <Campo
                titulo="Alternativa de emergencia, pídele al usuario que ingrese su contraseña"
                name="password"
                placeholder="Ingresa tu contraseña como cliente"
                type="password"
                autoComplete="off"
            />
        </div>
        <Boton>Marcar como “entregado”</Boton>
    </form>
);
}
