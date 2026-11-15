import { useRef, useState } from 'react';
import Boton from '../Boton.jsx';

// Un código textual conserva los ceros iniciales y cada envío espera la actualización de la vista.
export default function FinalizarReembolso({ solicitud, accion }) {
  const [codigo, setCodigo] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState('');
  const bloqueo = useRef(false);

  async function finalizar(e) {
    e.preventDefault();
    if (bloqueo.current) return;
    bloqueo.current = true;
    setEnviando(true);
    setError('');
    try {
      await accion('finalizar-reembolso', { id: solicitud.id, codigo });
      setCodigo('');
    } catch (e) {
      setError(e.message);
    } finally {
      bloqueo.current = false;
      setEnviando(false);
    }
  }

  return <form className="finalizar-reembolso" onSubmit={finalizar}>
    <label>Ingresa el código de reembolso
      <input type="text" inputMode="numeric" autoComplete="off" required pattern="[0-9]{6}"
        minLength={6} maxLength={6} value={codigo} disabled={enviando}
        placeholder="Código de seis dígitos" onChange={e => setCodigo(e.target.value.replace(/[^0-9]/g, '').slice(0, 6))} />
    </label>
    <p>Al finalizar confirmas que entregaste ${solicitud.total.toFixed(2)} MXN en efectivo al cliente.</p>
    {error && <p role="alert" className="error-formulario">{error}</p>}
    <Boton type="submit" cargando={enviando} disabled={enviando || !/^[0-9]{6}$/.test(codigo)}>Finalizar reembolso</Boton>
  </form>;
}
