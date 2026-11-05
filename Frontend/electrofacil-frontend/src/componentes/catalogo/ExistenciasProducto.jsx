import { useState } from "react";
import { Campo } from "../componentes.jsx";

// El 15% propone un umbral inicial; una elección manual deja de seguir el borrador de stock.
export default function ExistenciasProducto({ producto, disabled }) {
  const [stock, setStock] = useState(producto.stock_fisico ?? "");
  const [referencia, setReferencia] = useState(producto.stock_referencia ?? "");
  const [manual, setManual] = useState(Boolean(producto.id));
  const porcentaje =
    Number(stock) > 0 ? (Number(referencia) * 100) / Number(stock) : 0;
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
        onChange={(e) => {
          setStock(e.target.value);
          if (!manual)
            setReferencia(
              e.target.value === ""
                ? ""
                : Math.floor((Number(e.target.value) * 15) / 100),
            );
        }}
      />
      <Campo
        titulo={<strong>Stock de referencia</strong>}
        name="stock_referencia"
        type="number"
        min="0"
        max="2147483647"
        step="1"
        value={referencia}
        required
        disabled={disabled}
        aria-describedby="ayuda-stock"
        onChange={(e) => {
          setManual(true);
          setReferencia(e.target.value);
        }}
      />
      <input
        type="hidden"
        name="referencia_original"
        value={producto.id ? producto.stock_referencia : ""}
      />
      <p className="ayuda-stock" id="ayuda-stock">
        Si el stock disponible está por debajo de este valor, los clientes no
        podrán hacer pedidos de este producto. Por defecto se coloca el 15% del
        stock físico inicial
      </p>
      <output aria-live="polite">
        Porcentaje de escasez:{" "}
        {Number.isFinite(porcentaje)
          ? porcentaje.toLocaleString("es-MX", { maximumFractionDigits: 2 })
          : "—"}
        %
      </output>
      {producto.id && (
        <p>
          <strong>Unidades reservadas:</strong> {producto.stock_reservado}. Las
          existencias no pueden ser menores que esta cantidad.
        </p>
      )}
    </>
  );
}
