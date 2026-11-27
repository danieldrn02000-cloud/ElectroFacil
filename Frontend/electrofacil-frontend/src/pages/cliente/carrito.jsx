import { leerRetornoPasarela } from "../../services/retornoPasarela.js";
import Boton from "../../componentes/Boton.jsx";
import InformacionPagos from "../../componentes/pagos/InformacionPagos.jsx";
import { useRef, useState, useEffect } from "react";
import { Imagen } from "../../componentes/componentes.jsx";
import HorarioRecoleccion from "../../componentes/HorarioRecoleccion.jsx";
import ConfirmarEntrega from "../../componentes/ConfirmarEntrega.jsx";
import BotonMercadoPago from "../../componentes/pagos/BotonMercadoPago.jsx";
import { crearPreferenciaWallet as prepararWallet } from "../../services/preferenciaWallet.js";

// Misma lectura para cliente y personal; solo el personal puede confirmar una venta.
export default function Carrito({
  items = [],
  carrito,
  carritoRevision,
  carritoPagoEnLinea,
  cambiarCantidad,
  quitar,
  confirmar,
  navegar,
  accion,
  mostrador = false,
}) {
  const [mostrarInformacion, setMostrarInformacion] = useState(false);
  const [metodo, setMetodo] = useState(mostrador ? "efectivo" : "fisico");
  const [fechaProgramada, setFechaProgramada] = useState("");
  const [confirmando, setConfirmando] = useState(false);
  const [ocupado, setOcupado] = useState(false);
  const bloqueo = useRef(false);
  const [error, setError] = useState("");
  const [verificandoRetorno, setVerificandoRetorno] = useState(
    () => !mostrador && Boolean(leerRetornoPasarela()),
  );
  const accionActual = useRef(accion);
  useEffect(() => {
    accionActual.current = accion;
  }, [accion]);
  useEffect(() => {
    if (mostrador) return;
    let activo = true,
      enCurso = false;
    async function revisar() {
      const id = leerRetornoPasarela();
      if (!activo || !id || enCurso) return;
      enCurso = true;
      setVerificandoRetorno(true);
      try {
        await accionActual.current("retomar-checkout", {
          id,
          desde: "Carrito",
        });
      } catch (e) {
        if (activo) setError(e.message);
      } finally {
        enCurso = false;
        if (activo) setVerificandoRetorno(false);
      }
    }
    // pageshow cubre Atrás con BFCache; la llamada inicial cubre la recarga del documento.
    queueMicrotask(revisar);
    window.addEventListener("pageshow", revisar);
    return () => {
      activo = false;
      window.removeEventListener("pageshow", revisar);
    };
  }, [mostrador]);
  const subtotal =
    items.reduce(
      (suma, i) => suma + Math.round(i.precio * 100) * i.cantidad,
      0,
    ) / 100;
  const pagoEnLinea = !mostrador && metodo === "virtual";
  const pagoEnCurso = Boolean(carrito?.checkout_id);
  const mostrarTotalEnLinea =
    pagoEnLinea && !pagoEnCurso && carritoPagoEnLinea?.total != null;
  const restringidos = items.filter(
    (i) =>
      i.producto.estado === "agotado" ||
      (!mostrador && i.producto.estado !== "disponible"),
  );
  const noDisponibles =
    items.some(
      (i) =>
        !i.producto.activo ||
        !i.producto.categoria_activa ||
        i.cantidad > i.producto.stock_disponible,
    ) || restringidos.length > 0;

  async function modificar(operacion, propagar = false) {
    if (bloqueo.current) {
      if (propagar)
        throw new Error("Espera a que termine la operación actual.");
      return;
    }
    bloqueo.current = true;
    setOcupado(true);
    setError("");
    try {
      return await operacion();
    } catch (fallo) {
      setError(fallo.message);
      if (propagar) throw fallo;
    } finally {
      bloqueo.current = false;
      setOcupado(false);
    }
  }

  function enviar(e) {
    e.preventDefault();
    if (!items.length || ocupado || verificandoRetorno || noDisponibles) return;
    if (!mostrador && metodo === "virtual") return;
    if (mostrador) setConfirmando(true);
    else if (fechaProgramada) {
      return modificar(() =>
        confirmar({
          metodo,
          carrito_id: carrito.id,
          revision: carritoRevision,
          fecha_programada: fechaProgramada,
        }),
      );
    }
  }

  const pagoDeshabilitado =
    (!mostrador && !fechaProgramada) ||
    !items.length ||
    ocupado ||
    verificandoRetorno ||
    confirmando ||
    noDisponibles;
  async function crearPreferenciaWallet() {
    if (!mostrarTotalEnLinea)
      throw new Error(
        "Revisa el importe y el estado de tu carrito antes de pagar en línea.",
      );
    if (pagoDeshabilitado)
      throw new Error(
        "Completa el horario y revisa los productos antes de pagar.",
      );
    return modificar(
      () =>
        prepararWallet(confirmar, {
          carrito_id: carrito.id,
          revision: carritoRevision,
          fecha_programada: fechaProgramada,
          total: carritoPagoEnLinea.total,
        }),
      true,
    );
  }
  return (
    <div
      className={`carrito-layout ${mostrador ? "carrito-mostrador" : "carrito-cliente"}`}
    >
      <section>
        {verificandoRetorno && (
          <p role="status">Comprobando tu regreso de Mercado Pago…</p>
        )}
        {!verificandoRetorno && carrito?.checkout_id && (
          <Boton
            onClick={() =>
              navegar("ProcesandoPago", { id: carrito.checkout_id })
            }
          >
            Consultar pago en curso
          </Boton>
        )}
        <h1>{mostrador ? "Carrito para pedido en mostrador" : "Carrito"}</h1>
        {error && (
          <p role="alert" className="error-formulario">
            {error}
          </p>
        )}
        {restringidos.length > 0 && (
          <div
            role="status"
            className={`aviso-disponibilidad ${restringidos.some((i) => i.producto.estado === "agotado") ? "aviso-rojo" : "aviso-amarillo"}`}
          >
            <p>
              No se pueden agregar{" "}
              {restringidos
                .map((i) => `${i.nombre} (${i.producto.estado})`)
                .join(", ")}
              , porque sus existencias son escasas o agotadas. Retíralos para
              continuar.
            </p>
          </div>
        )}
        <div
          className="lista"
          tabIndex={0}
          role="region"
          aria-label="Items del carrito"
          aria-busy={ocupado}
        >
          {!items.length && <p>El carrito está vacío.</p>}
          {items.map((item) => (
            <article className="carrito-fila" key={item.id}>
              <Imagen src={item.imagen} texto="Imagen del producto" />
              <div className="carrito-datos">
                <p>{item.nombre}</p>
                <div className="carrito-cantidad">
                  <span>Cantidad: {item.cantidad}</span>
                  <Boton
                    type="button"
                    aria-label={`Aumentar ${item.nombre}`}
                    disabled={
                      ocupado ||
                      verificandoRetorno ||
                      confirmando ||
                      item.cantidad >= item.producto.stock_disponible ||
                      !item.producto.activo ||
                      !item.producto.categoria_activa ||
                      (!mostrador && item.producto.estado !== "disponible")
                    }
                    onClick={() => modificar(() => cambiarCantidad(item.id, 1))}
                  >
                    +
                  </Boton>
                  <Boton
                    type="button"
                    aria-label={`Disminuir ${item.nombre}`}
                    disabled={
                      ocupado ||
                      verificandoRetorno ||
                      confirmando ||
                      item.cantidad <= 1
                    }
                    onClick={() =>
                      modificar(() => cambiarCantidad(item.id, -1))
                    }
                  >
                    −
                  </Boton>
                </div>
                <p>
                  Estado:{" "}
                  <span
                    className={`estado-producto estado-producto-${item.producto.estado}`}
                  >
                    {item.producto.estado}
                  </span>
                </p>
                <p>
                  Subtotal: $
                  {(
                    (Math.round(item.precio * 100) * item.cantidad) /
                    100
                  ).toFixed(2)}
                </p>
                {(!item.producto.activo ||
                  !item.producto.categoria_activa ||
                  item.cantidad > item.producto.stock_disponible) && (
                  <p className="error-formulario">
                    Revisa la cantidad o quita este producto: no hay existencias
                    suficientes disponibles.
                  </p>
                )}
              </div>
              <Boton
                type="button"
                disabled={ocupado || verificandoRetorno || confirmando}
                onClick={() => modificar(() => quitar(item.id))}
              >
                Quitar
              </Boton>
            </article>
          ))}
        </div>
      </section>

      <form className="carrito-resumen" onSubmit={enviar}>
        <header className="carrito-resumen-encabezado">
          <h1>Resumen</h1>
          <Boton
            type="button"
            className="carrito-ayuda"
            aria-label="Información sobre pagos"
            title="Información sobre pagos"
            onClick={() => setMostrarInformacion(true)}
          >
            <svg
              viewBox="0 0 24 24"
              width="22"
              height="22"
              aria-hidden="true"
              focusable="false"
            >
              <circle cx="12" cy="12" r="10" fill="currentColor" />
              <circle cx="12" cy="7" r="1.3" fill="white" />
              <path
                d="M12 10v7"
                stroke="white"
                strokeWidth="2.4"
                strokeLinecap="round"
              />
            </svg>
          </Boton>
        </header>
        <div className="recuadro">
          <div className="carrito-importes" aria-live="polite">
            <p className="carrito-total">
              <strong>
                MONTO A PAGAR: $
                {mostrarTotalEnLinea
                  ? carritoPagoEnLinea.total
                  : subtotal.toFixed(2)}
              </strong>
            </p>
          </div>
          <fieldset
            className="metodos-carrito"
            disabled={ocupado || verificandoRetorno || confirmando}
          >
            <legend>Método de pago:</legend>
            {(mostrador
              ? [
                  ["efectivo", "Efectivo"],
                  ["tarjeta", "Tarjeta"],
                ]
              : [
                  ["fisico", "Pagar en tienda al recoger"],
                  ["virtual", "Pagar en línea con Mercado Pago"],
                ]
            ).map(([valor, texto]) => (
              <label key={valor} data-seleccionado={metodo === valor}>
                <input
                  type="radio"
                  name="metodo"
                  value={valor}
                  checked={metodo === valor}
                  onChange={() => setMetodo(valor)}
                />
                {texto}
              </label>
            ))}
          </fieldset>
          {!mostrador && carritoPagoEnLinea && (
            <p className="carrito-condiciones-pago">
              El monto mínimo para pagar en línea es $
              {carritoPagoEnLinea.minimo} MXN. El pago en línea incluye una
              comisión de Mercado Pago.
            </p>
          )}
          {pagoEnLinea && !mostrarTotalEnLinea && (
            <p className="carrito-condiciones-pago" role="status">
              {pagoEnCurso
                ? "Consulta el pago en curso para continuar."
                : "Agrega productos para alcanzar el mínimo o elige pagar en tienda."}
            </p>
          )}
          {mostrarTotalEnLinea && (
            <>
              <p><b>Total: </b>${subtotal.toFixed(2)}</p>
              <p><b>Comisión de Mercado Pago: </b>${carritoPagoEnLinea.comision}</p>
            </>
          )}
          {!mostrador && <HorarioRecoleccion onChange={setFechaProgramada} />}
        </div>
        {pagoEnLinea ? (
          mostrarTotalEnLinea && (
            <BotonMercadoPago
              deshabilitado={pagoDeshabilitado}
              crearPreferencia={crearPreferenciaWallet}
            />
          )
        ) : (
          <Boton
            type="submit"
            className="continuar-carrito"
            disabled={pagoDeshabilitado}
          >
            {mostrador ? "Finalizar pedido" : "Crear pedido"}
          </Boton>
        )}
      </form>
      {mostrarInformacion && (
        <InformacionPagos
          mostrador={mostrador}
          cerrar={() => setMostrarInformacion(false)}
        />
      )}
      {confirmando && (
        <ConfirmarEntrega
          total={subtotal}
          cerrar={() => setConfirmando(false)}
          confirmar={() =>
            confirmar({
              carrito_id: carrito.id,
              revision: carritoRevision,
              metodo,
            })
          }
        />
      )}
    </div>
  );
}
