import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '../src/styles/estilos.css'
import './styles/acceso.css'
import './styles/interfaces.css'
import './styles/catalogo-informes.css'
import './styles/sugerencias.css'
import './styles/tema-petroleo.css'
import './styles/carga.css'
import './styles/secciones-petroleo.css'
import './styles/ajustes-interfaz.css'
import './styles/movimiento-y-registros.css'
import './styles/codigo-registro.css'
import './styles/cuenta-y-notificaciones.css'
import './styles/moderacion-usuarios.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
