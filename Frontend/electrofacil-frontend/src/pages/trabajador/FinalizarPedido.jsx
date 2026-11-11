import Boton from "../../componentes/Boton.jsx";
import CamaraRecoleccion from "../../componentes/pedidos/CamaraRecoleccion.jsx";
import { useEntregaPedido } from "../../hooks/useEntregaPedido.js";

// El pago se elige antes de identificar: una validación correcta entrega el pedido en el servidor.
export default function FinalizarPedido({
  //recibe el pedido seleccionado, la accion y navegar (para poder regresar a los detalles)
  seleccion: pedido,
  accion,
  navegar,
}) {
  //controladores de pantalla:
  const entrega = useEntregaPedido(pedido, accion); //administra el metodo de pago, codigo, contraseña, apertura de camara, errores y solictud en curso
  //listo se activa cuadno el pedido esta listo o en prorroga y tenga registrada su preparación 
  const listo = Boolean(
    (pedido.estado === "listo" || (pedido.estado === "prorroga" && pedido.listo_en)) &&
    pedido.detalles.length &&
    pedido.detalles.every((d) => d.listo),
  );
  //deshabilitador de botones si no esta listo, si se esta enviando la entrega o si la camara esta abierta
  const bloqueado = !listo || entrega.enviando || entrega.camara;
  
  return (
    <section className="finalizacion-pedido">
      <h1>Finalización de pedido</h1>
      <p>
        Pedido #{pedido.id} · Total: ${pedido.total.toFixed(2)}
      </p>
      {pedido.metodo === "virtual" ? <p>Pago en línea confirmado. No debes cobrar nuevamente.</p> : <fieldset className="pago-finalizacion" disabled={bloqueado}>
        <legend>
          Selecciona el pago físico recibido antes de identificar al cliente
        </legend>
        {["efectivo", "tarjeta"].map((m) => (
          <label key={m}>
            <input
              type="radio"
              name="pago-entrega"
              value={m}
              checked={entrega.metodo === m}
              onChange={() => entrega.setMetodo(m)}
            />
            {m === "efectivo" ? "Efectivo" : "Tarjeta"}
          </label>
        ))}
      </fieldset>}
      
      <Boton
        className="finalizacion-camara"
        disabled={bloqueado || !entrega.metodo}
        onClick={() => entrega.setCamara(true)}
      >
        Abrir cámara para identificar el QR
      </Boton>
      
      {/*Para QR, la camara devuelve el texto leido al hook */}
      {/*si se activa entrega.camara se abre la tag de camara de recolección, en modo leer y espera a que se cierre */}
      {entrega.camara && (
        <CamaraRecoleccion
          onLeer={entrega.leerQr}
          cerrar={() => entrega.setCamara(false)}
        />
      )}

      <div className="dos-columnas alternativas-recoleccion">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            entrega.entregar("codigo", entrega.codigo);
          }}
        >
          <label>
            Alternativa, ingresa código de recolección
            <input
              aria-label="Código de recolección"
              name="codigo"
              inputMode="numeric"
              autoComplete="off"
              pattern="[0-9]{6}"
              maxLength={6}
              required
              placeholder="Código de seis dígitos"
              value={entrega.codigo}
              disabled={bloqueado}
              onChange={(e) =>
                entrega.setCodigo(
                  e.target.value.replace(/[^0-9]/g, "").slice(0, 6),
                )
              }
            />
          </label>
          <Boton
            className="boton-validar-codigo"
            type="submit"
            disabled={
              bloqueado || !entrega.metodo || entrega.codigo.length !== 6
            }
            cargando={entrega.enviando}
          >
            Validar código y entregar
          </Boton>
        </form>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            entrega.entregar("password", entrega.password);
          }}
        >
          <label>
            Alternativa de emergencia: el cliente ingresa su contraseña
            <input
              aria-label="Contraseña del cliente"
              name="password-recoleccion"
              type="password"
              autoComplete="off"
              maxLength={128}
              required
              placeholder="Contraseña de la cuenta del cliente"
              value={entrega.password}
              disabled={bloqueado}
              onChange={(e) => entrega.setPassword(e.target.value)}
            />
          </label>
          <Boton
            type="submit"
            disabled={bloqueado || !entrega.metodo || !entrega.password}
            cargando={entrega.enviando}
          >
            Validar contraseña y entregar
          </Boton>
        </form>
      </div>
      {entrega.enviando && (
        <p role="status">Validando identificación y registrando entrega…</p>
      )}
      {entrega.error && (
        <p role="alert" className="error-formulario">
          {entrega.error}
        </p>
      )}
      {!listo && (
        <p role="status">
          Este pedido no está listo para entregar. Revisa su estado actualizado.
        </p>
      )}
      <Boton
        className="finalizacion-volver"
        disabled={entrega.enviando}
        onClick={() => navegar("DetallePedido", pedido)}
      >
        Volver a detalles
      </Boton>
    </section>
  );
}
