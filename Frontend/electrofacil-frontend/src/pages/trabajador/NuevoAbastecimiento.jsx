import { useRef, useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import { Campo } from "../../componentes/componentes.jsx";

// Selección dependiente y vista previa; el servidor vuelve a validar con stock bloqueado.
export default function NuevoAbastecimiento({ categorias, productos, accion, navegar }) {
  const [categoria, setCategoria] = useState("");
  const [productoId, setProductoId] = useState("");
  const [delta, setDelta] = useState("");
  const [referencia, setReferencia] = useState("");
  const [editada, setEditada] = useState(false);
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState("");
  const ocupado = useRef(false);
  const intento = useRef(null);
  const producto = productos.find((p) => String(p.id) === productoId);
  const opciones = productos.filter((p) => String(p.categoria_id) === categoria && p.activo);
  
  //para solucionar errore de navegador
  function generarUUID() {
  const generador = globalThis.crypto;

  if (typeof generador?.randomUUID === "function") {
    return generador.randomUUID();
  }

  if (typeof generador?.getRandomValues !== "function") {
    throw new Error("El navegador no permite generar el identificador.");
  }

  //permite generar una alternativa basada en crypto.getRandomValue() que permite generar el UUID sin depender de random UUID
  const bytes = generador.getRandomValues(new Uint8Array(16));
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;

  const hex = Array.from(bytes, b => b.toString(16).padStart(2, "0")).join("");
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}
 
  function seleccionar(id) {
    const p = productos.find((p) => String(p.id) === id);
    setProductoId(id); setReferencia(p?.stock_referencia ?? ""); setEditada(false); setDelta(""); setError("");
  }
  
  async function enviar(e) {
    e.preventDefault();
    if (ocupado.current) return;
    setError("");

    const cantidad = Number(delta);
    const umbral = Number(referencia);
    const fisico = producto?.stock_fisico + cantidad;
    
    if (
      !producto ||
      delta === "" ||
      !Number.isSafeInteger(cantidad) ||
      cantidad === 0
    ) {
      setError(
        "Selecciona un producto y un movimiento entero distinto de cero.",
      );
      return;
    }
    
    if (fisico < producto.stock_reservado || fisico > 2147483647) {
      setError(
        "El stock físico resultante no puede ser menor al reservado ni exceder el límite permitido.",
      );
      return;
    }
    
    if (
      editada &&
      (referencia === "" ||
        !Number.isSafeInteger(umbral) ||
        umbral < 0 ||
        (fisico > 0 ? umbral >= fisico : umbral !== 0))
    ) {
      setError(
        "La referencia debe ser un entero no negativo menor al stock físico resultante; si este es cero, usa cero.",
      );
      return;
    }
    
    const datos = {
      producto_id: producto.id,
      delta: cantidad,
      ...(editada ? { stock_referencia: umbral } : {}),
    };
    const firma = JSON.stringify(datos);
    
    if (intento.current?.firma !== firma)
      intento.current = { firma, clave: generarUUID() };
    ocupado.current = true;
    setEnviando(true);
    
    try {
      await accion("guardar-abastecimiento", {
        ...datos,
        clave_operacion: intento.current.clave,
      });
    } catch (fallo) {
      setError(fallo.message || "No se pudo registrar el movimiento.");
    } finally {
      ocupado.current = false;
      setEnviando(false);
    }
  }
  
  return (
    <form
      className="nuevo-abastecimiento"
      onSubmit={enviar}
      aria-busy={enviando}
    >
      <header className="encabezado">
        <h1>Registrar movimiento de inventario</h1>
        <Boton
          type="button"
          disabled={enviando}
          onClick={() => navegar("Inventario")}
        >
          Cancelar
        </Boton>
      </header>
      
      <div className="dos-columnas">
        <label>
          Categoría
          <select
            aria-label="Categoría"
            value={categoria}
            required
            disabled={enviando}
            onChange={(e) => {
              setCategoria(e.target.value);
              seleccionar("");
            }}
          >
      
            <option value="">Selecciona categoría</option>
            {categorias
              .filter((c) => c.activa)
              .map((c) => (
                <option key={c.id} value={c.id}>
                  {c.nombre}
                </option>
              ))}
          </select>
        </label>
      
        <label>
          Producto
          <select
            aria-label="Producto"
            value={productoId}
            required
            disabled={!categoria || enviando}
            onChange={(e) => seleccionar(e.target.value)}
          >
            <option value="">Selecciona producto</option>
            {opciones.map((p) => (
              <option key={p.id} value={p.id}>
                {p.nombre}
              </option>
            ))}
          </select>
      
          {categoria && !opciones.length && (
            <small>No hay productos activos en esta categoría.</small>
          )}
        </label>
      
        <div>
          <Campo
            titulo="Movimiento de stock"
            type="number"
            value={delta}
            min="-2147483647"
            max="2147483647"
            step="1"
            required
            disabled={!producto || enviando}
            placeholder="+5, −3"
            onChange={(e) => setDelta(e.target.value)}
          />
          <small>
            Indica cuántas unidades se añaden o retiran del stock físico.
          </small>
          {producto && (
            <p aria-live="polite">
              Stock físico: {producto.stock_fisico} →{" "}
              {producto.stock_fisico + Number(delta)} · Reservado:{" "}
              {producto.stock_reservado}
            </p>
          )}
        </div>
      
        <div>
          <Campo
            titulo="Stock de referencia"
            type="number"
            value={referencia}
            min="0"
            max="2147483647"
            step="1"
            required
            disabled={!producto || enviando}
            onChange={(e) => {
              setReferencia(e.target.value);
              setEditada(true);
            }}
          />
          <small>
            Si el stock disponible está por debajo de este valor, los clientes
            no podrán hacer pedidos de este producto. Se conserva al añadir o
            retirar existencias, salvo que lo modifiques explícitamente.
          </small>
        </div>
      </div>
      {error && (
        <p className="error-formulario" role="alert">
          {error}
        </p>
      )}
      <Boton
        type="submit"
        className="abastecimiento-guardar"
        disabled={!producto || enviando}
        cargando={enviando}
      >
        Registrar movimiento
      </Boton>
    </form>
  );
}
