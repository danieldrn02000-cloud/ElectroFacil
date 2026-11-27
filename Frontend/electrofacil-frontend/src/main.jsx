import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './styles/base.css'
import './styles/informes.css'
import './styles/general.css'
import './styles/acceso.css'
import './styles/productos.css'
import './styles/carrito.css'
import './styles/pedidos.css'
import './styles/reembolsos.css'
import './styles/usuarios.css'
import './styles/personal.css'
import './styles/historiales.css'
import './styles/pagos.css'
import './styles/sugerencias.css'
import './styles/navegacion.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
