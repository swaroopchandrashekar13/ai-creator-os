import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// In development the API runs on :8000; the dev server proxies to it.
export default defineConfig({
  plugins: [react()],
  base: './',   // relative asset links: the same build works on :8000 and under the studio's /fatal-flaws/
  server: { proxy: { '/api': 'http://localhost:8000', '/media': 'http://localhost:8000' } },
})
