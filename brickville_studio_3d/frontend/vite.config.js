import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
const alvo = 'http://127.0.0.1:' + (process.env.BRICKVILLE_PORTA || 8765)
export default defineConfig(({ mode }) => ({
  plugins: [react()], base: './',
  server: { host: '127.0.0.1', port: 5173, strictPort: true, proxy: { '/api': alvo, '/midia': alvo, '/saida': alvo, '/ws': { target: alvo, ws: true } } },
  build: { outDir: mode === 'demo' ? 'dist-demo' : 'dist', chunkSizeWarningLimit: 2000, rollupOptions: { output: { manualChunks: { tres: ['three'], cena: ['@react-three/fiber', '@react-three/drei', '@react-three/postprocessing'] } } } },
}))
