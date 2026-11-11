import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  // Configuración del servidor de Vite; el destino no se usa como URL del navegador.
  const env = loadEnv(mode, process.cwd(), ['API_PROXY_TARGET', 'VITE_API_URL', 'DEV_TUNNEL_HOSTS'])
  const apiAnterior = env.VITE_API_URL?.trim()
  // Compatibilidad con los .env existentes que apuntan directamente al backend.
  const destinoAnterior = /^https?:\/\//i.test(apiAnterior ?? '') ? apiAnterior : undefined
  const destino = env.API_PROXY_TARGET?.trim() || destinoAnterior || 'http://127.0.0.1:8000'

  return {
    plugins: [react()],
    // Proxy de desarrollo: mantiene frontend y cookies en el mismo sitio.
    server: {
      // Lista explícita para los hostnames HTTPS del túnel de VS Code.
      allowedHosts: (env.DEV_TUNNEL_HOSTS ?? "").split(",").map((h) => h.trim()).filter(Boolean),
      proxy: {
        '/api': {
          target: destino,
          ws: true,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api/, ''),
        },
      },
    },
  }
})
