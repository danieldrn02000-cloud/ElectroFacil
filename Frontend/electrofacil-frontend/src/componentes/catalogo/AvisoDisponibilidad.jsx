import { useState } from "react";
import Boton from "../Boton.jsx";

// Aviso local al entrar al producto; las restricciones se vuelven a validar en el servidor.
export default function AvisoDisponibilidad({ estado, personal }) {
  const [cerrado, setCerrado] = useState(false);
  if (cerrado || estado === "disponible") return null;
  return (
    <div
      className={`aviso-disponibilidad ${estado === "agotado" ? "aviso-rojo" : "aviso-amarillo"}`}
      role="status"
    >
      <p>
        {estado === "agotado"
          ? "No se puede agregar al carrito este producto porque sus existencias están agotadas."
          : personal
            ? "Este producto tiene existencias escasas. El personal puede vender las unidades disponibles en mostrador."
            : "No se puede agregar al carrito este producto porque sus existencias son escasas. Si aún quieres este producto, ¡ve lo más pronto posible a mostrador!"}
      </p>
      <Boton
        aria-label="Cerrar aviso de disponibilidad"
        onClick={() => setCerrado(true)}
      >
        X
      </Boton>
    </div>
  );
}
