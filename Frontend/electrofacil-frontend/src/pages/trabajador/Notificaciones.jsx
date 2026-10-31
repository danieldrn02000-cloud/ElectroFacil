import Boton from "../../componentes/Boton.jsx";
import { formatearFecha } from "../../utils/formatearFecha.js";

// Presentación del historial; reintentar solo muestra la acción pendiente.
export default function Notificaciones({ notificaciones = [], accion }) {
    return <section className="interfaz">
        <h1>Historial de notificaciones</h1>
        <div className="historial-tarjetas" tabIndex={0} role="region" aria-label="Registros consultados">
            {notificaciones.map((n) => <article className="tarjeta-registro" key={n.id}>
                <dl className="datos-ficha datos-dos-columnas">
                    {[
                        ["Destinatario", n.destinatario], ["Enviado en", formatearFecha(n.enviado_en)],
                        ["Estado", n.estado], ["Tipo", n.tipo], ["Intentos de envío", n.intentos],
                        ["Error", n.error], ["Creado en", formatearFecha(n.creado_en)],
                        ["Último intento en", formatearFecha(n.ultimo_intento_en)],
                    ].map(([titulo, valor]) => <div key={titulo}><dt>{titulo}</dt><dd>{valor ?? "—"}</dd></div>)}
                </dl>
                <Boton onClick={() => accion("reintentar-notificacion", { id: n.id })}>Reintentar envío</Boton>
            </article>)}
            {!notificaciones.length && <p className="estado-lista">No hay notificaciones para mostrar.</p>}
        </div>
    </section>;
}
