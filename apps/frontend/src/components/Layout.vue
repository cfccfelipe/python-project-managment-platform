<template>
  <div>
    <nav class="nav">
      <router-link to="/">Home</router-link>

      <!-- Mostrar Login y Registro solo si no hay token Y no estás ya en esas rutas -->
      <router-link v-if="!auth.token && route.path !== '/login'" to="/login">Login</router-link>
      <router-link v-if="!auth.token && route.path !== '/register'" to="/register">Register</router-link>

      <!-- Mostrar Dashboard y Logout solo si hay token -->
      <router-link v-if="auth.token" to="/dashboard">Dashboard</router-link>
      <button v-if="auth.token" @click="logout">Log out</button>
    </nav>

    <!-- ✅ Aquí se renderiza el contenido de la vista actual -->
    <main class="main">
      <slot />
    </main>
  </div>
</template>

<script setup>
import { useAuthStore } from '../store/auth'
import { useRouter, useRoute } from 'vue-router'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const logout = async () => {
  await auth.logout()
  router.push('/')
}
</script>

<style scoped>
.nav {
  display: flex;
  gap: 1rem;
  padding: 1rem;
  background-color: #f0f0f0;
}

.main {
  padding: 2rem;
}
</style>
