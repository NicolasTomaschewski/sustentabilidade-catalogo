import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Requisições para /api são repassadas à API FastAPI. Assim o frontend usa
// URLs relativas e não é preciso configurar CORS. Vale para o servidor de
// desenvolvimento (npm run dev) e para a pré-visualização do build (npm run preview).
const apiProxy = { '/api': 'http://127.0.0.1:8000' }

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: { proxy: apiProxy },
  preview: { proxy: apiProxy },
})
