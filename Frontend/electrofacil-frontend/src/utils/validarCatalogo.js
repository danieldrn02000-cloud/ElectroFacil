// Validación de presentación; el backend vuelve a aplicar las reglas de negocio.
export function prepararCatalogo(tipo, datos, id) {
  const nombre = String(datos.nombre ?? "").trim();

  if (!nombre || nombre.length > 100)
    throw new Error("El nombre es obligatorio y admite hasta 100 caracteres.");
  
  if (tipo === "categoria")
    {
    const icono = datos.icono?.size ? datos.icono : null;
    if (icono && icono.size > 128 * 1024) throw new Error("El icono no puede superar 128 KB.");
    if (icono && !icono.name.toLowerCase().endsWith(".svg")) throw new Error("Selecciona un icono SVG.");
    return { id, nombre, activa: datos.activa === "on", icono };
  }

  const precio = Number(datos.precio);
  const categoria = Number(datos.categoria_id);
  const stock = Number(datos.stock_fisico);
  const referencia = Number(datos.stock_referencia);
  const referenciaModificada = id == null || referencia !== Number(datos.referencia_original);
  
  if (!Number.isFinite(precio) || precio <= 0)
    throw new Error("El precio debe ser mayor que cero.");
  if (!Number.isSafeInteger(categoria) || categoria <= 0)
    throw new Error("Selecciona una categoría válida.");
 
  if (!Number.isSafeInteger(stock) || stock < 0)
    throw new Error(
      "Las existencias deben ser un entero mayor o igual a cero.",
    );
 
  if (!Number.isSafeInteger(referencia) || referencia < 0 || (referenciaModificada && (stock > 0 ? referencia >= stock : referencia !== 0)))
    throw new Error("El stock de referencia debe ser un entero no negativo menor al stock físico; si este es cero, usa cero.");
  const imagen = datos.imagen?.size ? datos.imagen : null;
  if (imagen && imagen.size > 5 * 1024 * 1024)
    throw new Error("La imagen no puede superar 5 MB.");
  if (
    imagen &&
    !["image/jpeg", "image/png", "image/webp"].includes(imagen.type)
  )
    throw new Error("Selecciona una imagen JPEG, PNG o WebP.");
  const documento = datos.documento?.size ? datos.documento : null;
  if (documento && documento.size > 10 * 1024 * 1024)
    throw new Error("El PDF no puede superar 10 MB.");
  if (documento && documento.type && documento.type !== "application/pdf")
    throw new Error("Selecciona un documento en formato PDF.");
  const valor = String(datos.valor ?? "").trim() || null;
  if (valor && valor.length > 100)
    throw new Error("El valor técnico admite hasta 100 caracteres.");
  return {
    id,
    nombre,
    precio: String(datos.precio),
    categoria_id: categoria,
    stock_fisico: stock,
    stock_referencia: referenciaModificada ? referencia : undefined,
    descripcion: String(datos.descripcion ?? "").trim() || null,
    valor,
    activo: datos.activo === "on",
    imagen,
    documento,
  };
}
