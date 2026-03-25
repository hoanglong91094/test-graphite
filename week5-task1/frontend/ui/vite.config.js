import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  build: {
    // Output goes to frontend/dist/ (one level up from frontend/ui/)
    outDir: '../dist',
    emptyOutDir: true,
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/test/setup.js',
  },
  server: {
    // Proxy API calls to the FastAPI backend during development
    proxy: {
      '/notes': 'http://127.0.0.1:8000',
      '/action-items': 'http://127.0.0.1:8000',
    },
  },
})
