import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // Em desenvolvimento, requisições para /api são repassadas à API FastAPI.
    // Assim o frontend usa URLs relativas e não é preciso configurar CORS.
    proxy: {
      '/api': 'http://127.0.0.1:8000',
    },
  },
})
