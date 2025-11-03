import { defineStore } from 'pinia'
import axios from 'axios'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || null,
    user: null, // opcional, puede eliminarse si no se usa
  }),
  actions: {
    async login(email, password) {
      const res = await axios.post('/auth/login', {
        email,
        password,
      })
      this.token = res.data.access_token
      localStorage.setItem('token', this.token)
    },

    async logout() {
      try {
        await axios.post('/auth/logout', { token: this.token })
      } catch (err) {
        console.warn('Error al cerrar sesión:', err.response?.data)
      }
      this.token = null
      this.user = null
      localStorage.removeItem('token')
    },
  },
})

