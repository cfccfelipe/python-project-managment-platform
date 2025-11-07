import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')

  return {
    plugins: [vue()],
    resolve: {
      alias: {
        '@': path.resolve(__dirname, './src'),
      },
    },
    build: {
      outDir: 'dist',
      emptyOutDir: true,
      sourcemap: false,
      minify: 'esbuild',
      target: 'es2015',
    },
    server: {
      // ✅ No proxy, no middleware — handled by Nginx or backend
      host: '0.0.0.0',
      port: 5173,
      strictPort: true,
    },
  }
})

// import { defineConfig, loadEnv } from 'vite'
// import vue from '@vitejs/plugin-vue'
// import path from 'path'
// import history from 'connect-history-api-fallback'

// export default defineConfig(({ mode }) => {
//   const env = loadEnv(mode, process.cwd(), '')
//   const apiBase = env.VITE_API_BASE || 'http://localhost:8000'

//   return {
//     plugins: [
//       vue(),
//       {
//         name: 'spa-fallback',
//         configureServer(server) {
//           server.middlewares.use(
//             history({
//               verbose: true,
//               disableDotRule: true,
//               htmlAcceptHeaders: ['text/html', 'application/xhtml+xml'],
//               rewrites: [
//                 // Deja pasar rutas backend al proxy
//                 { from: /^\/(auth|catalog|projects|project|reference|document)/, to: ctx => ctx.parsedUrl.pathname },
//               ],
//             })
//           )
//         },
//       },
//     ],
//     resolve: {
//       alias: {
//         '@': path.resolve(__dirname, './src'),
//       },
//     },
//     server: {
//       host: true,
//       port: 5173,
//       proxy: {
//         '^/(auth|catalog|projects|project|reference|document)': {
//           target: apiBase,
//           changeOrigin: true,
//           secure: false,
//           configure: (proxy) => {
//             proxy.on('proxyReq', (proxyReq, req) => {
//               if (req.method === 'OPTIONS') {
//                 proxyReq.setHeader('Access-Control-Request-Method', 'GET,POST,PUT,DELETE,OPTIONS')
//                 proxyReq.setHeader('Access-Control-Allow-Origin', '*')
//                 proxyReq.setHeader('Access-Control-Allow-Headers', 'Authorization, Content-Type')
//               }
//             })
//             proxy.on('error', (err, req) => {
//               console.error(`❌ Proxy error for ${req.url}:`, err.message)
//             })
//           },
//         },
//       },
//     },
//     build: {
//       outDir: 'dist',
//     },
//   }
// })
