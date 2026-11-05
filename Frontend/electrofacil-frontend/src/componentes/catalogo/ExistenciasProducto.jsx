import { useState } from "react";
import { Campo } from "../componentes.jsx";

// Ayuda de presentación; el backend sigue calculando y validando las existencias.
export default function ExistenciasProducto({ producto, disabled }) {
  const [stock, setStock] = useState(producto.stock_fisico ?? 0);
  const [porcentaje, setPorcentaje] = useState(
    producto.porcentaje_escasez ?? 15,
  );
  const referencia = (Number(stock) * Number(porcentaje)) / 100;
  return (
    <>
      <Campo
        titulo={<strong>Existencias físicas totales</strong>}
        name="stock_fisico"
        type="number"
        min="0"
        max="2147483647"
        step="1"
        value={stock}
        required
        disabled={disabled}
        onChange={(evento) => setStock(evento.target.value)}
      />

      <p className="ayuda-stock" id="ayuda-stock">
        Indica el porcentaje mínimo de venta en línea. Se dejará de vender en
        línea si el stock disponible es menor al stock de referencia: stock
        físico × porcentaje de escasez ÷ 100.
      </p>

      <Campo
        titulo={<strong>Porcentaje de escasez</strong>}
        name="porcentaje_escasez"
        type="number"
        min="0"
        max="100"
        step="0.01"
        value={porcentaje}
        required
        disabled={disabled}
        aria-describedby="ayuda-stock"
        onChange={(evento) => setPorcentaje(evento.target.value)}
      />
      <output aria-live="polite">
        Stock de referencia:{" "}
        {Number.isFinite(referencia)
          ? referencia.toLocaleString("es-MX", { maximumFractionDigits: 2 })
          : "—"}{" "}
        unidades.
      </output>
      {producto.id && (
        <p>
          <strong>Unidades reservadas:</strong> {producto.stock_reservado}. 
        </p>
      )}
    </>
  );
}
