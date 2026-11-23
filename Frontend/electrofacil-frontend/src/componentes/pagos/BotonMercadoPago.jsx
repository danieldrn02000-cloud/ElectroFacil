import { useEffect, useState } from 'react';
import { Wallet, initMercadoPago } from '@mercadopago/sdk-react';

//obtiene la public key de MP y si existe lo inicializa
const PUBLIC_KEY = import.meta.env.VITE_MP_PUBLIC_KEY?.trim(); 
if (PUBLIC_KEY) initMercadoPago(PUBLIC_KEY, { locale: 'es-MX' });
const initialization = { redirectMode: 'self' }; //indica que se abre la pagina de MP en la misma pestaña
//configuración del diseño del botón
const customization = { theme: 'default', customStyle: { hideValueProp: true, buttonHeight: '56px' } };

// El SDK dibuja su marca oficial; la preferencia se crea únicamente al pulsar el botón.
export default function BotonMercadoPago({ deshabilitado, crearPreferencia }) {
  const [listo, setListo] = useState(false); //indicador de si esta listo
  const [error, setError] = useState(''); //indica errores
  useEffect(() => {
    //si no hay public key manda error
    if (!PUBLIC_KEY) {
      console.error('[ElectroFacil][MercadoPago Wallet]', {codigo:'MP_PUBLIC_KEY_MISSING', variable:'VITE_MP_PUBLIC_KEY'});
      return;
    }
  }, []);

  function fallo(diagnostico) {
    console.error('[ElectroFacil][MercadoPago Wallet]', diagnostico);
    setError('No pudimos cargar el botón de Mercado Pago. Recarga la página para volver a intentarlo.');
  }

  if (!PUBLIC_KEY)
    return (
      <p role="alert">
        El pago en línea no está disponible por ahora. Puedes elegir pagar en
        mostrador.
      </p>
    );
  return (
    <div className="carrito-wallet">
      {!listo && !error && <p role="status">Cargando Mercado Pago…</p>}
      <div
        inert={deshabilitado || undefined}
        aria-disabled={deshabilitado}
        className="carrito-wallet-control"
      >
        <Wallet
          initialization={initialization}
          customization={customization}
          locale="es-MX"
          onReady={() => setListo(true)}
          onError={fallo}
          onSubmit={crearPreferencia}
        />
      </div>
      {error && <p role="alert">{error}</p>}
    </div>
  );
}
