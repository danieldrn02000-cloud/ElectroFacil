import {
  leerRetornoPasarela,
  registrarSalidaPasarela,
} from "../../services/retornoPasarela.js";
import { esFalloTemporalCheckout } from "../../utils/reintentoCheckout.js";
import { useEffect, useState, useRef } from "react";
import {
  consultarCheckout,
  reintentarCheckout,
  cancelarCheckout,
} from "../../services/checkout.js";
import Boton from "../../componentes/Boton.jsx";

// La URL de retorno solo identifica el intento: nunca acredita el pago.
//recibe id de seleccion y navegar
export default function ProcesandoPago({ idSeleccion, navegar, accion }) {
  const [error, setError] = useState("");
  const [checkout, setCheckout] = useState(null);
  const [errorCancelacion, setErrorCancelacion] = useState("");  //muestra error si sale
  const cancelacion = useRef(false); //indicador de cancelacion
  const consultaVersion = useRef(0); //indica la versión
  const [cancelando, setCancelando] = useState(false); //indica si la cancelacion está en curso
  const [revision, setRevision] = useState(0); //contador de revision
  const [pausa, setPausa] = useState(null);
  const detenerActual = useRef(null);
  const accionActual = useRef(accion);
  useEffect(() => {
    accionActual.current = accion;
  }, [accion]);
  useEffect(() => {
    const controlador = new AbortController();
    const version = consultaVersion.current; //se asigna el valor de version
    let timer;
    let primeraConsulta = true;
    
    function detener(motivo) {
      clearTimeout(timer);
      clearTimeout(limite);
      controlador.abort();
      setPausa(motivo);
    }
    const limite = setTimeout(() => {
      detener("limite");
      setError(
        "No pudimos confirmar tu pago en este momento. Si Mercado Pago lo aprobó, no vuelvas a pagar. Puedes salir y consultar el estado después.",
      );
    }, 60000);

    detenerActual.current = detener;
    async function consultar() {
      try {
        // La respuesta actual puede confirmar el pedido, nunca una respuesta vieja de otra consulta.
        const retorno = primeraConsulta && leerRetornoPasarela() === idSeleccion;
        const revisar = revision > 0 && primeraConsulta;
        primeraConsulta = false;
        
        const resultado = retorno
          ? await accionActual.current("retomar-checkout", {
              id: idSeleccion,
              desde: "ProcesandoPago",
            })
          : await consultarCheckout(idSeleccion, controlador.signal, revisar);
        
          //si se pierde la señal o si la version es diferente a la consulta actual retorna
        if (controlador.signal.aborted || version !== consultaVersion.current)
          return;
        
        //si se está cancelando y el resultado no corresponde y ademas el resultado es del pedido retorna
        if (cancelacion.current &&
          !["cancelando", "cancelado", "revision"].includes(resultado.estado) &&
          !resultado.pedido_id
        )
          return;
        
          setCheckout(resultado);//se asigna el resultado
        setError("");

        if (resultado.pedido_id) {
          clearTimeout(limite);
          navegar(
            resultado.pedido_objetivo_id ? "DetallePedido" : "PedidoRealizado",
            { id: resultado.pedido_id },
            true,
          );
          return;
        }

        //si el estado es cancelado
        if (resultado.estado === "cancelado") {
          clearTimeout(limite);
          navegar(
            resultado.pedido_objetivo_id ? "DetallePedido" : "Carrito",
            resultado.pedido_objetivo_id
              ? { id: resultado.pedido_objetivo_id }
              : null,
            true,
          );
          return;
        }
        if (resultado.estado === "revision") {
          detener("permanente");
          setError(
            "El pago requiere revisión del personal antes de confirmar tu pedido. No vuelvas a pagar.",
          );
          return;
        }

        if (resultado.estado === "fallido") {
          clearTimeout(limite);
          navegar("falloPago", { id: idSeleccion }, true);
          return;
        }
      } catch (e) {
        if (controlador.signal.aborted || version !== consultaVersion.current)
          return;
        
        setError(e.message);
        if (!esFalloTemporalCheckout(e)) {
          detener("permanente");
          return;
        }
      }
      // Solo los resultados pendientes y errores temporales continúan, hasta un minuto.
      timer = setTimeout(consultar, 5000);
    }
    consultar();
    return () => {
      controlador.abort();
      clearTimeout(timer);
      clearTimeout(limite);
      detenerActual.current = null;
    };
  }, [idSeleccion, navegar, revision]);

  //CANCELAR PROCESO DE PAGO
  async function cancelar() {
    if (cancelando) return; //si esta cancelando se regresa
    
    detenerActual.current?.("cancelando"); //si se deteiene el actual se pone cancelando
    let continuar = true;
    
    consultaVersion.current += 1; //se aumenta uno
    cancelacion.current = true; //cancelacion ahora es true
    setCancelando(true); //imprime el resultado en panta
    setError("");
    setErrorCancelacion("");
    
    try {
      //espera respuesta y la imprime
      const resultado = await cancelarCheckout(idSeleccion);
      setCheckout(resultado);
    
      if (resultado.pedido_id) {
        navegar(
          resultado.pedido_objetivo_id ? "DetallePedido" : "PedidoRealizado",
          { id: resultado.pedido_id },
          true,
        );
        return;
      }
    
      if (resultado.estado === "cancelado") {
        navegar(
          resultado.pedido_objetivo_id ? "DetallePedido" : "Carrito",
          resultado.pedido_objetivo_id
            ? { id: resultado.pedido_objetivo_id }
            : null,
          true,
        );
        return;
      }
    } catch (e) {
      setErrorCancelacion(e.message);
      if (!esFalloTemporalCheckout(e)) {
        continuar = false;
        setPausa("permanente");
      }
    } finally {
      cancelacion.current = false;
      setCancelando(false);
    
      if (continuar) {
        setPausa(null);
        setRevision((r) => r + 1);
      }
    }
  }

  return (
    <section className="resultado-checkout">
      <div className="espera-checkout" role="status">
        {!pausa && <span className="spinner-pago" aria-hidden="true" />}
        <h1>
          {pausa && pausa !== "cancelando"
            ? "Tu pago sigue pendiente de confirmación"
            : checkout?.estado === "cancelando" || cancelando
              ? "Confirmando la cancelación de tu pago"
              : "Esperando el resultado de tu pago"}
          <br />
          {!pausa && "Por favor espera un momento…"}
        </h1>
      </div>
      <p>
        Estamos comprobando el resultado con Mercado Pago. Salir de esta página
        no confirma ni cancela el cobro.
      </p>
      {checkout?.estado === "cancelando" && (
        <p>
          Estamos cerrando el intento y comprobando que no haya un cobro
          aprobado. Puede tardar al menos un minuto; las reservas se liberarán
          al confirmar la cancelación.
        </p>
      )}
      {!pausa &&
        checkout?.checkout_url &&
        !["cancelando", "revision"].includes(checkout.estado) && (
          <a
            href={checkout.checkout_url}
            onClick={() => registrarSalidaPasarela(idSeleccion)}
          >
            Abrir Mercado Pago
          </a>
        )}
      {!pausa && (
        <Boton
          type="button"
          className="checkout-cancelar"
          onClick={cancelar}
          disabled={
            cancelando || ["cancelando", "revision"].includes(checkout?.estado)
          }
          cargando={cancelando}
          textoCargando="Cancelando…"
        >
          Cancelar proceso de pago
        </Boton>
      )}
      {pausa && pausa !== "cancelando" && (
        <div className="acciones-checkout">
          <Boton
            onClick={() => {
              setPausa(null);
              setError("");
              setErrorCancelacion("");
              setRevision((r) => r + 1);
            }}
          >
            Consultar estado
          </Boton>
          <Boton onClick={() => navegar("Principal")}>Volver al inicio</Boton>
        </div>
      )}
      {(errorCancelacion || error) && (
        <p role="alert">
          {errorCancelacion || error}{" "}
          {!pausa &&
            checkout?.estado !== "revision" &&
            "Se volverá a consultar el resultado."}
        </p>
      )}
    </section>
  );
}

//interfaz de fallo de pago, recibimos idSeleccion y navegamos
export function FalloPago({ idSeleccion, navegar }) {
  const [error, setError] = useState("");

  // Reabrir la pasarela en esta misma pestaña.
  async function reintentar() {
    try {
      //obtenemos intento de reintentar checkout, le mandamos idSeleccion
      const intento = await reintentarCheckout(idSeleccion);

      // Si el pago ya se confirmó, mostrar el pedido existente.
      if (intento.pedido_id) {
        navegar(
          intento.pedido_objetivo_id ? "DetallePedido" : "PedidoRealizado",
          { id: intento.pedido_id },
        );
        return;
      }
      // Conservar la ruta de recuperación y salir hacia Mercado Pago.
      registrarSalidaPasarela(intento.id);
      navegar("Carrito", null, true);
      window.location.assign(intento.checkout_url);
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <section className="resultado-checkout">
      <h1>
        Ocurrió un <span className="error-formulario">problema</span> al pagar
        con Mercado Pago…
      </h1>
      <div className="acciones-checkout">
        <Boton onClick={() => navegar("Carrito")}>Volver al carrito</Boton>
        <Boton onClick={reintentar}>Reintentar</Boton>
        <Boton
          onClick={() =>
            navegar("CambioMetodoPagoCheckout", { id: idSeleccion })
          }
        >
          Cambiar método de pago
        </Boton>
      </div>
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
