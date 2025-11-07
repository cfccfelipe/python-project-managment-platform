import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import { useAuthStore } from './store/auth'
import api from './axios' // ✅ Importa Axios para configurar headers

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)

const bootstrap = async () => {
  const auth = useAuthStore()

  // ✅ Sincroniza token en Axios antes de llamar fetchUser
  if (auth.token && !auth.user) {
    api.defaults.headers.common.Authorization = `Bearer ${auth.token}`
    await auth.fetchUser()
  }

  // ✅ Protege rutas que requieren autenticación
  router.beforeEach((to, from, next) => {
    if (to.meta.requiresAuth && !auth.token) {
      next({ name: 'login' })
    } else {
      next()
    }
  })

  app.mount('#app')
}

bootstrap()
