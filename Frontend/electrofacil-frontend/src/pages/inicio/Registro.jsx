
import { Acceso, Campo } from "../../componentes/componentes.jsx";
export default function Registro({ accion }) {
    return (
    <Acceso>
        <form
            className="formulario registro"
            onSubmit={(e) => {
            e.preventDefault(); //previene que salte a la siguiente pagina
            const datos = Object.fromEntries(new FormData(e.currentTarget)); //obtencion de datos
            //currentTarget tiene asignada la funcion que esta manejando al evento
            const campo = e.currentTarget.elements.confirmacion;  
            //validacion de contraseña con setCustomValidity, que permite establecer un mensaje de error personalizado
            campo.setCustomValidity(
                datos.password === datos.confirmacion
                ? ""
                : "Las contraseñas no coinciden",
            );

            //Si los datos son correctos, proseguimos
            if (e.currentTarget.reportValidity()) accion("registrar", datos);
        }}
        >
            <Campo name="registro" placeholder="Registro" required />
            <Campo name="nombre" placeholder="Nombre" required />
            <Campo name="apellidos" placeholder="Apellido(s)" required />
            <Campo
                name="correo"
                placeholder="Correo institucional"
                type="email"
                required
            />
        <Campo
            name="password"
            placeholder="Contraseña"
            type="password"
            autoComplete="new-password"
            required
        />
        <Campo
            name="confirmacion"
            placeholder="Confirmar contraseña"
            type="password"
            autoComplete="new-password"
            required
            onInput={(e) => e.target.setCustomValidity("")}
        />
            <button>INICIAR SESIÓN</button>
    </form>
    </Acceso>
    );
}
