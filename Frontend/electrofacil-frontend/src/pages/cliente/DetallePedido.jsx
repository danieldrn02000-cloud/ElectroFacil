import Boton from "../../componentes/Boton.jsx";
import { puedeSolicitarReembolso } from '../../utils/reembolsosPedido.js';
import { formatearFechaPedido } from '../../utils/fechaPedido.js';
import HistorialPedido from "../../componentes/HistorialPedido.jsx";
import { Imagen } from "../../componentes/componentes.jsx";
import { useState } from "react";
import { useRecoleccionPedido } from "../../hooks/useRecoleccionPedido.js";
import QrPantallaCompleta from "../../componentes/pedidos/QrPantallaCompleta.jsx";
import ConfirmarCancelacion from "../../componentes/pedidos/ConfirmarCancelacion.jsx";

export default function DetallePedido({
  seleccion: p,
  accion,
  navegar,
  personal = false,
}) {
  const todosListos = p.detalles.length > 0 && p.detalles.every((d) => d.listo);
  const [mostrarQr, setMostrarQr] = useState(false);
  const [cancelando, setCancelando] = useState(false);
  
  const editable = ["pendiente", "listo", "prorroga"].includes(p.estado) && !p.entregado_en && !p.cancelado_en;
  const cancelable = ["pendiente", "listo", "prorroga"].includes(p.estado) && !p.entregado_en && !p.cancelado_en;
  const { recoleccion, errorRecoleccion, cargandoRecoleccion } = useRecoleccionPedido(p, !personal);
  
  return (
    <section className="detalle-pedido-flujo">
      <h1>
        <strong>Pedido #{p.id}</strong>
      </h1>
      <div className="dos-columnas pedido-resumen-personal">
        <div>
          <p>
            <b>Fecha de recolección programada: </b>
            {p.programada}
          </p>
          <p>
            <b>Fecha de creación del pedido: </b> {p.fechaCompleta}
          </p>
          <p>
            <b>Usuario: </b>
            {p.registro_usuario}
          </p>
          {p.listo_en && (
            <p>
              <b>Pedido listo en: </b>
              {p.listo}
            </p>
          )}
          {p.limite_retiro && (
            <p>
              <b>Limite de retiro: </b> {formatearFechaPedido(p.limite_retiro)}
            </p>
          )}

          {p.limite_prorroga && (
            <p>
              <b>Límite de prórroga: </b> {p.limite}
            </p>
          )}
          {p.entregado_en && (
            <p>
              <b>Pedido entregado en: </b> {p.entregado}
            </p>
          )}
          {p.estado === "cancelado" && p.cancelado_en && (
            <p>
              <b>Pedido cancelado en: </b> {p.entregado}
            </p>
          )}
        </div>
        <div>
          {!personal && p.fecha_programada && (
            <div className="recoleccion-cliente">
              <Boton
                className="pedido-ver-qr"
                disabled={!recoleccion}
                onClick={() => setMostrarQr(true)}
              >
                Ver QR
              </Boton>
              {cargandoRecoleccion && (
                <p role="status">Cargando código de recolección…</p>
              )}

              {errorRecoleccion && (
                <p role="alert" className="error-formulario">
                  {errorRecoleccion}
                </p>
              )}

              {recoleccion && (
                <>
                  <p>
                    <b>Código de recolección:</b>{" "}
                    <output className="codigo-recoleccion">
                      {recoleccion.codigo.slice(0, 3)}{" "}
                      {recoleccion.codigo.slice(3)}
                    </output>
                  </p>
                  {!recoleccion.valido && (
                    <small>
                      El QR y el código serán válidos cuando el pedido esté
                      listo.
                    </small>
                  )}
                </>
              )}
            </div>
          )}

         
          <p>
            <b>Estado del pedido: </b>{" "}
            <span className={`estado-pedido estado-${p.estado}`}>
              {p.estado.toUpperCase()}
            </span>
          </p>
           
          {p.estado!="cancelado" && p.pago!="reembolso pendiente"&&(
            <>
            <p>
              <b>Estado del pago </b>{" "}
              <span className={`estado-pedido estado-${p.pago}`}>
                {p.pago === "reembolso pendiente"
                  ? "ESPERA DE REEMBOLSO"
                  : p.pago.toUpperCase()}
              </span>
            </p>
            <p>
              <b>Método de pago: </b>{" "}
              {p.metodo === "virtual"
                ? "En línea"
                : p.metodo === "fisico"
                  ? "PAGO EN MOSTRADOR"
                  : p.metodo}
            </p>
          </>
          )}
          
          {personal &&
            (p.estado === "pendiente" ||
              (p.estado === "prorroga" && !p.listo_en)) && (
              <>
                <Boton
                  textoCargando="Marcando como listo"
                  disabled={!todosListos}
                  onClick={() => accion("pedido-listo", p)}
                >
                  Marcar pedido como listo
                </Boton>
                {!todosListos && (
                  <small>
                    Marca todos los productos como listos para continuar.
                  </small>
                )}
              </>
            )}
          {personal &&
            (p.estado === "listo" ||
              (p.estado === "prorroga" && p.listo_en && todosListos)) && (
              <Boton onClick={() => navegar("FinalizarPedido", p)}>
                Entregar pedido
              </Boton>
            )}

          {p.estado == "cancelado" && p.pago == "reembolso pendiente" ? (
            <p>
              Pedido fue cancelado por limite de prorroga, puedes solicitar un
              reembolso de tu dinero, indica el motivo
            </p> 
          ) : (
            ""
          )}
        </div>
      </div>
      <div className="lista">
        {p.detalles.map((d) => (
          <article className="pedido-producto" key={d.id}>
            <Imagen src={d.imagen} />
            <div>
              <p>{d.nombre}</p>
              <p>Cantidad: {d.cantidad}</p>
              <p>Subtotal: ${d.subtotal.toFixed(2)}</p>
            </div>
            {!personal ? (
              <Boton
                className="pedido-ver-producto"
                onClick={() => navegar("Producto", { id: d.producto_id })}
              >
                Ver producto
              </Boton>
            ) : d.listo ? (
              <strong className="producto-listo">Producto listo</strong>
            ) : personal &&
              (p.estado === "pendiente" ||
                (p.estado === "prorroga" && !p.listo_en)) ? (
              <Boton
                textoCargando="Marcando como listo"
                onClick={() =>
                  accion("detalle-listo", { pedido: p, detalle: d })
                }
              >
                Marcar como listo
              </Boton>
            ) : (
              <span>
                {p.estado === "cancelado"
                  ? "Producto no preparado"
                  : "Pendiente de preparación"}
              </span>
            )}
          </article>
        ))}
      </div>
      {!personal && puedeSolicitarReembolso(p) && (
        <Boton
          className="reembolso-amarillo"
          onClick={() => navegar("solicitarReembolso", p)}
        >
          Solicitar reembolso
        </Boton>
      )}
      {!personal && !p.entregado_en && p.estado !== "cancelado" && (
        <div className="pedido-acciones-cliente">
          <Boton
            className="pedido-accion-neutra"
            disabled={!editable || Boolean(p.reprogramado_en)}
            onClick={() => navegar("Reprogramacion", p)}
            title={
              p.reprogramado_en
                ? "El pedido ya fue reprogramado una vez"
                : undefined
            }
          >
            Reprogramar pedido
          </Boton>
          {!(p.metodo === "virtual" && p.pago === "finalizado") && (
            <Boton
              className="pedido-accion-neutra"
              disabled={!["pendiente", "listo"].includes(p.estado)}
              onClick={() => navegar("CambioMetodoPago", p)}
            >
              Cambiar método de pago
            </Boton>
          )}
          <Boton
            className="detalle-pedido-cancelar"
            disabled={!cancelable}
            onClick={() => setCancelando(true)}
          >
            Cancelar pedido
          </Boton>
        </div>
      )}
      <HistorialPedido eventos={p.historial} />
      {mostrarQr && recoleccion && (
        <QrPantallaCompleta
          qr={recoleccion.qr}
          pedidoId={p.id}
          cerrar={() => setMostrarQr(false)}
        />
      )}
      {cancelando && (
        <ConfirmarCancelacion
          confirmar={() => accion("cancelar-pedido", p)}
          cerrar={() => setCancelando(false)}
        />
      )}
    </section>
  );
}
