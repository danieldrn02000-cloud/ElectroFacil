import { useRef, useState } from "react";

// Una lectura autoriza una sola solicitud; ninguna credencial se guarda en URL o almacenamiento.
export function useEntregaPedido(pedido, accion) {
  const [metodo, setMetodo] = useState(pedido.metodo === "virtual" ? "mercadopago" : "");
  const [codigo, setCodigo] = useState("");
  const [password, setPassword] = useState("");
  const [camara, setCamara] = useState(false);
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);
  const ocupado = useRef(false);

  async function entregar(identificacion, credencial) {
    if (ocupado.current) return;
    //si no hay metodo de pago retorna
    if (!metodo) {
      setError(
        "Selecciona el pago físico recibido antes de identificar al cliente.",
      );
      return;
    }
    //revisa que el codigo tenga seis digitos y que sean nuemeros
    if (identificacion === "codigo" && !/^[0-9]{6}$/.test(credencial)) {
      setError("Ingresa el código de seis dígitos.");
      return;
    }

    if (!credencial) {
      setError("Ingresa la contraseña del cliente.");
      return;
    }

    ocupado.current = true;
    setEnviando(true);
    setCamara(false);
    setError("");
    setPassword("");

    //solicita accion al back y manda pedido, metodo, id, y credencial
    try {
      await accion("entregar-pedido", {
        pedido,
        metodo,
        identificacion,
        credencial,
      });
      setCodigo("");

    } catch (fallo) {
      setError(fallo.message || "No se pudo entregar el pedido.");
    } finally {
      ocupado.current = false;
      setEnviando(false);
    }
  }

  //funcion para leer el qr
  function leerQr(texto) {
    setCamara(false);
    const partes = /^electrofacil:recoger:([0-9]+):([A-Za-z0-9_-]{43})$/.exec(
      texto,
    );
    if (!partes || Number(partes[1]) !== pedido.id) {
      setError("El QR no corresponde a este pedido.");
      return;
    }
    return entregar("qr", partes[2]);
  }
  return {
    metodo,
    setMetodo,
    codigo,
    setCodigo,
    password,
    setPassword,
    camara,
    setCamara,
    error,
    enviando,
    entregar,
    leerQr,
  };
}
