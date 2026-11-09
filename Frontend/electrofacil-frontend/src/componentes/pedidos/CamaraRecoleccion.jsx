import { useEffect, useRef, useState } from "react";
import Boton from "../Boton.jsx";

// Cerrar el lector o salir de la pantalla siempre detiene las pistas de la cámara.
export default function CamaraRecoleccion({ onLeer, cerrar }) {
  const video = useRef(null);
  const lectura = useRef(onLeer);
  const [error, setError] = useState("");
  
  //Este efecto actualiza la función onLeer 
  useEffect(() => {
    lectura.current = onLeer;
  }, [onLeer]);

  useEffect(() => {
    //abrir camara y preparar lector
    let cancelado = false,
      leido = false,
      controles,
      stream;
    
      //detiene tanto ZXing como las pistas de vidoe del navegador
      function detener() {
      controles?.stop();
      stream?.getTracks().forEach((pista) => pista.stop());
    }
    
    async function abrir() {
      //se comprueba que exista la fucnion de usar la camara    
      if (!navigator.mediaDevices?.getUserMedia)
        throw new Error(
          "No se pudo abrir la camara, usa las alternativas.",
        );

        //al abrir el lector se importa ZXing
        const { BrowserQRCodeReader } = await import("@zxing/browser");
      if (cancelado) return;//si se cancela retorna

      //solicitud de video
      stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: "environment" } }, //environmente expresa preferencia por la camara trasera del telefono, si no está disponible utiliza otra camará
        audio: false, //audio desactivado
      });

      if (cancelado) {
        detener();
        return;
      }
      //lectura del QR:
      //ZXing analiza los fotogramas y llama al callback
      controles = await new BrowserQRCodeReader().decodeFromStream(
        stream,
        video.current,

        (resultado, _error, control) => {
          //esta condicion eviat porcesar lecturas incompletas, repetidas o posteriores al cierre:
          if (!resultado || leido || cancelado) return;
          
          //cuando detecta el QR detiene el lector y la camara
          leido = true;
          control.stop();
          detener();
          //Envío del contenido:
          lectura.current(resultado.getText());
        },
      );
    
      if (cancelado || leido) detener();
    }
    abrir().catch((fallo) => {
      detener();
      if (!cancelado)
        setError(
          fallo.name === "NotAllowedError"
            ? "Permite el acceso a la cámara o utiliza otra forma de identificación."
            : fallo.message || "No se pudo abrir la cámara.",
        );
    });
    return () => {
      cancelado = true;
      detener();
    };
  }, []);
  
  //activa la camara, indica si hay error o que instrucciones al cliente
  return (
    <div className="camara-recoleccion">
      <video
        ref={video}
        muted
        playsInline
        aria-label="Cámara para leer el código QR"
      />
      {error ? (
        <p role="alert" className="error-formulario">
          {error}
        </p>
      ) : (
        <p role="status">Apunta la cámara al QR del cliente.</p>
      )}
      <Boton onClick={cerrar}>Cerrar cámara</Boton>
    </div>
  );
}
