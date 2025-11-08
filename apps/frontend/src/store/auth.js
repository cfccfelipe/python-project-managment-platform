import { defineStore } from 'pinia'
import api from '../axios'

function isTokenExpired(token) {
  try {
    const payload = JSON.parse(atob(token.split('.')[1]))
    const now = Math.floor(Date.now() / 1000)
    return payload.exp && payload.exp < now
  } catch {
    return true
  }
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token'),
    user: null,
    sessionReady: false,
  }),

  getters: {
    isAuthenticated: (state) => !!state.token,
  },

  actions: {
    async login(email, password) {
      try {
        const res = await api.post('/auth/login', { email, password })
        this.token = res.data.access_token
        localStorage.setItem('token', this.token)
        api.defaults.headers.common.Authorization = `Bearer ${this.token}` // ✅ sincroniza token
        await this.fetchUser()
      } catch (err) {
        console.warn('❌ Error al iniciar sesión:', err.response?.data?.detail || err.message)
        this.sessionReady = false
        throw err
      }
    },

    async fetchUser() {
      if (!this.token || isTokenExpired(this.token)) {
        console.warn('⚠️ Token vencido o inválido')
        this.token = null
        localStorage.removeItem('token')
        delete api.defaults.headers.common.Authorization
        this.sessionReady = false
        return
      }

      // ✅ sincroniza token antes de llamar /auth/me
      api.defaults.headers.common.Authorization = `Bearer ${this.token}`

      try {
        const res = await api.get('/auth/me', { timeout: 3000 })
        this.user = res.data
        this.sessionReady = true
        console.log('✅ Usuario cargado:', this.user)
      } catch (err) {
        const status = err.response?.status
        const msg = err.response?.data?.detail || err.message

        if (status === 401 || status === 422) {
          console.warn('⚠️ Token inválido o expirado:', msg)
          this.token = null
          localStorage.removeItem('token')
          delete api.defaults.headers.common.Authorization
        } else {
          console.warn('❌ Error al cargar usuario:', msg)
        }

        this.user = null
        this.sessionReady = false
      }
    },

    async logout() {
      try {
        await api.post('/auth/logout')
      } catch (err) {
        console.warn('⚠️ Error al cerrar sesión:', err.response?.data?.detail || err.message)
      }

      this.token = null
      this.user = null
      this.sessionReady = false
      localStorage.removeItem('token')
      delete api.defaults.headers.common.Authorization
    },
  },
})
