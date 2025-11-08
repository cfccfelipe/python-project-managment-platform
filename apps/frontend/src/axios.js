import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || 'http://localhost:8000',
})

// ✅ Interceptor defensivo: usa localStorage como fallback
api.interceptors.request.use(
  (config) => {
    // Solo agrega el token si no está ya definido
    if (!config.headers.Authorization) {
      const token = localStorage.getItem('token')
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
        console.log('🔐 Interceptor — token adjuntado desde localStorage')
      } else {
        console.warn('⚠️ Interceptor — token no disponible en localStorage')
      }
    }
    return config
  },
  (error) => Promise.reject(error)
)

export default api
