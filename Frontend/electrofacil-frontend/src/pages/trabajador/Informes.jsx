import Boton from "../../componentes/Boton.jsx";
import GraficaHorizontal from "../../componentes/GraficaHorizontal.jsx";
import { useInformeSemanal } from "../../hooks/useInformeSemanal.js";
import {
  formatearFecha,
  formatearFechaCalendario,
} from "../../utils/formatearFecha.js";
import {
  hoyMexico,
  lunesSemana,
  sumarDias,
  monedaInforme,
  textoVariacion,
} from "../../utils/informeSemanal.js";

//color de gráficas
const ENTREGADOS = {
  clave: "entregados",
  nombre: "Pedidos entregados",
  color: "#3279b9",
};

const REALIZADOS = {
  clave: "realizados",
  nombre: "Pedidos realizados",
  color: "#8260ba",
};

const CANCELADOS = {
  clave: "cancelados",
  nombre: "Pedidos cancelados",
  color: "#c54141",
};

//formato de hora
const horario = (hora) =>
  `${String(hora).padStart(2, "0")}:00–${String((hora + 1) % 24).padStart(2, "0")}:00`;

export default function Informes({ usuario }) {
  const { informe, error, cargando, semana, setSemana, actualizar } =
    useInformeSemanal(usuario?.registro);

  const hoy = hoyMexico(); //
  const actual = lunesSemana(hoy);
  const inicio = semana || informe?.periodo.inicio || actual;
  const fin = sumarDias(inicio, 6);
  
  return (
    <section className="interfaz informes-pagina" aria-busy={cargando}>
      <header className="informes-encabezado">
        <h1>Informe semanal</h1>
  
        <div className="informes-periodo">
          <span>Periodo</span>
          <label>
            <span>Inicio de semana</span>
            <input
              type="date"
              aria-label="Elegir semana"
              value={inicio}
              max={hoy}
              onChange={(e) => {
                const lunes = lunesSemana(e.target.value);
                if (lunes) setSemana(lunes);
              }}
            />
          </label>
          <span>a</span>
  
          <label>
            <span>Fin de semana</span>
            <input
              type="date"
              aria-label="Fin de la semana"
              value={fin}
              readOnly
            />
          </label>
        </div>
      </header>
  
      <div className="informes-navegacion">
        <Boton
          disabled={cargando}
          onClick={() => setSemana(sumarDias(inicio, -7))}
        >
          ← Semana anterior
        </Boton>
  
        <Boton
          disabled={cargando || inicio >= actual}
          onClick={() => setSemana(sumarDias(inicio, 7))}
        >
          Semana siguiente →
        </Boton>
  
        <Boton
          disabled={cargando || inicio === actual}
          onClick={() => setSemana("")}
        >
          Semana actual
        </Boton>
  
        <Boton disabled={cargando} onClick={actualizar}>
          Actualizar informe
        </Boton>

      </div>
      <p className="informe-periodo-lectura">
        <b>{formatearFechaCalendario(inicio)} a {formatearFechaCalendario(fin)} </b>
      </p>
      {cargando ? (
        <div className="informe-cargando" role="status">
          <span className="spinner-boton" aria-hidden="true" />
          Consultando el informe semanal…
        </div>
      ) : error ? (
        <div className="informe-error">
          <p role="alert">{error.message}</p>
          <Boton onClick={actualizar}>Reintentar consulta</Boton>
        </div>
      ) : (
        informe && <ContenidoInforme informe={informe} />
      )}
    </section>
  );
}

function ContenidoInforme({ informe }) {
  const {
    resumen,
    comparacion,
    anterior,
    periodo,
    dias,
    categorias,
    hallazgos,
  } = informe;
  
  const prioridades = hallazgos.prioridades
    .map((id) => categorias.find((c) => c.id === id))
    .filter(Boolean);
  
  const filasDias = dias.map((d) => ({
    ...d,
    id: d.fecha,
    etiqueta: d.dia,
    entregados: d.laborable ? d.entregados : null,
  }));
  
  const filasCategorias = categorias.map((c) => ({
    ...c,
    etiqueta: `${c.nombre}${c.activa ? "" : " (inactiva)"}`,
  }));
  
  return (
    <>
      <div className="informe-introduccion">
        <p>
          · Se registraron un total de{" "}
          <strong>{resumen.entregados} ventas</strong> de pedidos entregados.
        </p>
        <p>
          · Ingresos por entregas:{" "}
          <strong>{monedaInforme(resumen.ingresos)}</strong> MXN.
        </p>
        <p>· {textoVariacion(comparacion.entregados)}</p>
        <p className="informe-comparacion-ingresos">
          · {textoVariacion(comparacion.ingresos, "ingresos")}
        </p>
        <p className="informe-base-comparacion">· 
          Semana anterior: {anterior.entregados} ventas ·{" "}
          {monedaInforme(anterior.ingresos)} MXN ·{" "}
          {formatearFechaCalendario(periodo.anterior_inicio)} al{" "}
          {formatearFechaCalendario(periodo.anterior_fin)}.
        </p>
      </div>
  
      {periodo.en_curso && (
        <p className="informe-nota">
          Semana en curso: cifras hasta {formatearFecha(periodo.generado_en)}.
          La comparación utiliza la semana anterior completa.
        </p>
      )}
      {!resumen.entregados && !resumen.realizados && !resumen.cancelados && (
        <p className="informe-vacio">
          No se registró actividad de pedidos en esta semana.
        </p>
      )}
      <dl className="informe-indicadores">
        <div>
          <dt>Pedidos realizados</dt>
          <dd>{resumen.realizados}</dd>
        </div>
        <div>
          <dt>Cancelaciones registradas</dt>
          <dd>{resumen.cancelados}</dd>
        </div>
        <div>
          <dt>Componentes entregados</dt>
          <dd>{resumen.componentes}</dd>
        </div>
        <div>
          <dt>Ticket promedio</dt>
          <dd>{monedaInforme(resumen.ticket_promedio)}</dd>
        </div>
      </dl>
      <GraficaHorizontal
        titulo="Ventas y pedidos por día"
        descripcion="Cantidad de pedidos. Entregados: lunes a viernes; realizados y cancelados: lunes a domingo."
        filas={filasDias}
        series={[ENTREGADOS, REALIZADOS, CANCELADOS]}
      />
      {!!hallazgos.entregas_fin_semana && (
        <p className="informe-nota">
          Se registraron {hallazgos.entregas_fin_semana} entregas en fin de
          semana. Están incluidas en los totales y en las cifras por categoría.
        </p>
      )}
      <div className="informe-hallazgos">
        <article>
          <h3>Días con más ventas</h3>
          <p>
            {hallazgos.dias_mas_ventas.join(" / ") ||
              "Sin entregas registradas."}
          </p>
        </article>
        <article>
          <h3>Días con más pedidos realizados</h3>
          <p>
            {hallazgos.dias_mas_pedidos.join(" / ") ||
              "Sin pedidos registrados."}
          </p>
        </article>
        <article>
          <h3>Horario con más entregas</h3>
          <p>
            {hallazgos.hora_pico
              ? `${hallazgos.hora_pico.horas.map(horario).join(" / ")} (${hallazgos.hora_pico.ventas} ventas por horario)`
              : "Sin entregas registradas."}
          </p>
        </article>
      </div>
      <GraficaHorizontal
        titulo="Ventas y pedidos por categoría"
        descripcion="Todas las categorías, de mayor a menor número de pedidos entregados. Cada pedido cuenta una vez por categoría."
        filas={filasCategorias}
        series={[ENTREGADOS, REALIZADOS]}
      />

      <section
        className="informe-surtido"
        aria-labelledby="prioridades-surtido"
      >
        <h2 id="prioridades-surtido">Prioridades de surtido</h2>
        <p>
          Se consideran las unidades entregadas, las solicitadas y los productos
          con existencias bajas. El inventario corresponde al momento de la
          consulta.
        </p>
        {prioridades.length ? (
          <ol>
            {prioridades.map((c) => (
              <li key={c.id}>
                <h3>{c.nombre}</h3>
                <p>
                  {c.unidades_entregadas} componentes entregados y{" "}
                  {c.unidades_realizadas} solicitados en la semana.
                </p>
                <p>
                  {c.agotados} productos agotados · {c.escasos} productos
                  escasos.
                </p>
              </li>
            ))}
          </ol>
        ) : (
          <p>
            No hay demanda registrada en categorías activas para sugerir
            prioridades de surtido.
          </p>
        )}
      </section>
      
      <details className="informe-tabla">
        <summary>Ver cifras por categoría</summary>
        <div
          className="informe-tabla-contenedor"
          role="region"
          aria-label="Cifras por categoría"
          tabIndex={0}
        >
          <table>
            <caption>Resultados semanales e inventario actual</caption>
            <thead>
              <tr>
                <th scope="col">Categoría</th>
                <th scope="col">Pedidos entregados</th>
                <th scope="col">Pedidos realizados</th>
                <th scope="col">Componentes entregados</th>
                <th scope="col">Ingresos</th>
                <th scope="col">Productos agotados / escasos</th>
              </tr>
            </thead>
            <tbody>
              {categorias.map((c) => (
                <tr key={c.id}>
                  <th scope="row">
                    {c.nombre}
                    {!c.activa && " (inactiva)"}
                  </th>
                  <td>{c.entregados}</td>
                  <td>{c.realizados}</td>
                  <td>{c.unidades_entregadas}</td>
                  <td>{monedaInforme(c.ingresos)}</td>
                  <td>
                    {c.agotados} / {c.escasos}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
      <footer className="informe-metodologia">
        <p>
          <b>Aclaraciones:</b>
          <ul>

          <li>Una venta corresponde a un pedido entregado.</li>
          <li>No se contemplan reembolsos</li>
          <li>Los pedidos realizados se cuentan por su fecha de creación  y las
          cancelaciones por su fecha de cancelación, puede haber un pedido solicitado la semana anterior que se canceló en la semana actual</li>
          </ul>
        </p>
        
      </footer>
    </>
  );
}
