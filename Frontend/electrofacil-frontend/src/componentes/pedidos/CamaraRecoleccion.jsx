import { useEffect, useRef, useState } from "react";
import Boton from "../Boton.jsx";

// Cerrar el lector o salir de la pantalla siempre detiene las pistas de la cámara.
export default function CamaraRecoleccion({ onLeer, cerrar }) {
  const video = useRef(null);
  const lectura = useRef(onLeer);
  const [error, setError] = useState("");
  useEffect(() => { lectura.current = onLeer; }, [onLeer]);
  useEffect(() => {
    let cancelado = false, leido = false, controles, stream;
    function detener() {
      controles?.stop();
      stream?.getTracks().forEach((pista) => pista.stop());
    }
    async function abrir() {
      if (!navigator.mediaDevices?.getUserMedia) throw new Error("La cámara requiere HTTPS o localhost. Usa el código de seis dígitos o la contraseña.");
      const { BrowserQRCodeReader } = await import("@zxing/browser");
      if (cancelado) return;
      stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: "environment" } }, audio: false });
      if (cancelado) { detener(); return; }
      controles = await new BrowserQRCodeReader().decodeFromStream(stream, video.current, (resultado, _error, control) => {
        if (!resultado || leido || cancelado) return;
        leido = true; control.stop(); detener();
        lectura.current(resultado.getText());
      });
      if (cancelado || leido) detener();
    }
    abrir().catch((fallo) => {
      detener();
      if (!cancelado) setError(fallo.name === "NotAllowedError" ? "Permite el acceso a la cámara o utiliza otra forma de identificación." : fallo.message || "No se pudo abrir la cámara.");
    });
    return () => { cancelado = true; detener(); };
  }, []);
  return <div className="camara-recoleccion">
    <video ref={video} muted playsInline aria-label="Cámara para leer el código QR" />
    {error ? <p role="alert" className="error-formulario">{error}</p> : <p role="status">Apunta la cámara al QR del cliente.</p>}
    <Boton onClick={cerrar}>Cerrar cámara</Boton>
  </div>;
}
