// Prefijo visual fijo: el formulario envía únicamente el número, sin el signo $.
export default function PrecioProducto({ precio, disabled }) {
  return (
    <label className="campo">
      <span><strong>Precio</strong></span>
      <span className="campo-moneda">
        <span aria-hidden="true">$</span>
        <input
          aria-label="Precio"
          name="precio"
          type="number"
          min="0.01"
          max="99999999.99"
          step="0.01"
          defaultValue={precio}
          required
          disabled={disabled}
        />
      </span>
    </label>
  );
}
