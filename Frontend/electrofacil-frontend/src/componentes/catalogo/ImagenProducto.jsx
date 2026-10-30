import { useEffect, useState } from "react";
import { Imagen } from "../componentes.jsx";

// Un único archivo y su vista previa; las URLs temporales se liberan al reemplazarlo.
//actual referencia  la imagen actual, disabled administra si se muestra o no
export default function ImagenProducto({ actual, disabled }) {
  const [vistaPrevia, setVistaPrevia] = useState("");
  useEffect(
    () => () => {
      if (vistaPrevia) URL.revokeObjectURL(vistaPrevia); //liberacion de direcciones temporal
    },
    [vistaPrevia],
  );

  function seleccionar(evento) {
    //cuando eliges un archivo evento.target es el input, files contiene los archivos seleccionados y ?.[0] obtiene el primero de la lista
    const archivo = evento.target.files?.[0];
    setVistaPrevia(archivo ? URL.createObjectURL(archivo) : "");
  }

  return (
    <section
      className="selector-imagen-producto"
      aria-label="Selección y vista previa de imagen"
    >
      <label className="campo">
        <span>{actual ? "Cambiar imagen" : "Añadir imagen"}</span>
        <input
          aria-label="Imagen del producto"
          name="imagen"
          type="file"
          accept="image/jpeg,image/png,image/webp"
          disabled={disabled}
          onChange={seleccionar}
        />
      </label>
      <small>
        Una imagen por producto. JPEG, PNG o WebP, hasta 5 MB. Si eliges otra,
        sustituirá la actual; si no eliges ninguna, se conserva.
      </small>
      {(vistaPrevia || actual) && (
        <Imagen src={vistaPrevia || actual} texto="Vista previa del producto" />
      )}
    </section>
  );
}
