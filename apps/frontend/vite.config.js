import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    proxy: {
      '^/(auth|catalog|projects|project|reference|document)': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
        // Permite métodos como OPTIONS para CORS preflight
        configure: (proxy, options) => {
          proxy.on('proxyReq', (proxyReq, req) => {
            if (req.method === 'OPTIONS') {
              proxyReq.setHeader('Access-Control-Request-Method', 'GET,POST,PUT,DELETE,OPTIONS')
            }
          })
        },
      },
    },
  },
})
