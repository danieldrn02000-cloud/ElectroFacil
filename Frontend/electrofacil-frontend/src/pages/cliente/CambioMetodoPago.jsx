import { useEffect, useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import {
  consultarCheckout,
  consultarPagoPedido,
  iniciarPagoPedido,
  cambiarPagoMostrador,
} from "../../services/checkout.js";
import {
  leerRetornoPasarela,
  registrarSalidaPasarela,
  resolverRetornoPasarela,
} from "../../services/retornoPasarela.js";

export default function CambioMetodoPago({
  seleccion: pedido,
  idSeleccion,
  navegar,
}) {
  const [intento, setIntento] = useState(null); //indicador de intento
  const [error, setError] = useState(""); //imprime erorr
  const [cargando, setCargando] = useState(true); //indicador de cargando

  useEffect(() => {
    const controlador = new AbortController(); //se asigna controlador
    const retorno = leerRetornoPasarela(); //obtiene retorno

    async function obtener() {
      if (!pedido) return consultarCheckout(idSeleccion, controlador.signal);
      
      const actual = await consultarPagoPedido(pedido.id, controlador.signal);
      return actual && retorno === actual.id
        ? resolverRetornoPasarela(retorno)
        : actual;
    }
    obtener()
      .then((resultado) => {
        if (!controlador.signal.aborted) {
          setIntento(resultado);
      
          if (resultado?.pedido_id)
            navegar("DetallePedido", { id: resultado.pedido_id }, true);
        }
      })
      .catch((e) => {
        if (!controlador.signal.aborted) setError(e.message);
      })
      .finally(() => {
        if (!controlador.signal.aborted) setCargando(false);
      });
    return () => controlador.abort();
  }, [pedido, idSeleccion, navegar]);

  async function cambiar() {
    setError("");
    try {
      if (pedido) {
        const resultado = await iniciarPagoPedido(pedido.id);
        if (resultado.pedido_id) {
          navegar("DetallePedido", { id: resultado.pedido_id }, true);
          return;
        }
        if (resultado.estado === "fallido") {
          navegar("falloPago", { id: resultado.id });
          return;
        }
        if (["cancelando", "revision"].includes(resultado.estado)) {
          navegar("ProcesandoPago", { id: resultado.id });
          return;
        }
      
        registrarSalidaPasarela(resultado.id);
        window.location.assign(resultado.checkout_url);
      } else {
      
        const resultado = await cambiarPagoMostrador(idSeleccion);
        if (resultado.pedido_mostrador_id)
          navegar("DetallePedido", { id: resultado.pedido_mostrador_id }, true);
        else if (resultado.pedido_id)
          navegar(
            resultado.pedido_objetivo_id ? "DetallePedido" : "PedidoRealizado",
            { id: resultado.pedido_id },
            true,
          );
        else if (resultado.estado === "cancelado")
          navegar("Carrito", null, true);
        else {
          setIntento(resultado);
          setError(
            "El pago todavía está pendiente de resolución. Consulta su estado antes de cambiar a mostrador.",
          );
        }
      }
    } catch (e) {
      setError(e.message);
    }
  }

  async function conservarMostrador() {
    setError("");
    try {
      const resultado = await cambiarPagoMostrador(intento.id);
      if (resultado.pedido_id || resultado.pedido_mostrador_id)
        navegar(
          "DetallePedido",
          { id: resultado.pedido_id ?? resultado.pedido_mostrador_id },
          true,
        );
      else
        setError(
          "El pago todavía necesita confirmación. Consulta su estado antes de pagar en mostrador.",
        );
      setIntento(resultado);
    } catch (e) {
      setError(e.message);
    }
  }

  const pagado = pedido?.metodo === "virtual" && pedido?.pago === "finalizado";
  const permitido = pedido
    ? ["pendiente", "listo"].includes(pedido.estado) &&
      pedido.metodo === "fisico" &&
      !pagado
    : Boolean(intento);
  
  
    return (
    <section className="cambio-pago-pagina">
      <h1>Cambiar método de pago</h1>
      <p>Si deseas pagar de otra manera puedes cambiar tu método de pago.</p>
      <p>
        Tu método de pago actual es:{" "}
        <strong>
          {pedido?.metodo === "fisico" ? "Pago en mostrador" : "En línea"}
        </strong>
        .
      </p>
      {pedido ? (
        <p>
          Tu pedido conservará el pago en mostrador hasta que Mercado Pago
          confirme el pago exitoso.
        </p>
      ) : (
        <p>
          Antes de pagar en mostrador comprobaremos que no haya un cobro en
          línea aprobado o pendiente.
        </p>
      )}
      {pagado && <p>Este pedido ya está pagado en línea.</p>}
      <Boton
        className="cambio-pago-pendiente"
        disabled={cargando || !permitido}
        textoCargando={pedido ? "Abriendo Mercado Pago…" : "Comprobando pago…"}
        onClick={cambiar}
      >
        {pedido
          ? "Pagar en línea con Mercado Pago"
          : "Cambiar a pago en mostrador"}
      </Boton>
      {!pedido && intento && (
        <Boton onClick={() => navegar("ProcesandoPago", { id: idSeleccion })}>
          Consultar estado del pago
        </Boton>
      )}
      {pedido && intento && intento.estado !== "cancelado" && (
        <div className="acciones-checkout">
          <Boton onClick={() => navegar("ProcesandoPago", { id: intento.id })}>
            Consultar pago en curso
          </Boton>
          <Boton onClick={conservarMostrador}>
            Conservar pago en mostrador
          </Boton>
        </div>
      )}
      {error && (
        <p role="alert" className="error-formulario">
          {error}
        </p>
      )}
      <Boton
        onClick={() => navegar(pedido ? "DetallePedido" : "Carrito", pedido)}
      >
        {pedido ? "Volver a detalles" : "Volver al carrito"}
      </Boton>
    </section>
  );
}
