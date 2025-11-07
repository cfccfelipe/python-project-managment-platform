<template>
  <div class="layout">
    <header class="nav">
      <router-link to="/" class="logo">ProjectPulse</router-link>

      <nav class="links">
        <!-- ✅ Mostrar login/register si no hay token, incluso si sessionReady es false -->
        <template v-if="!auth.token">
          <router-link v-if="route.name !== 'login'" to="/login" class="btn">Login</router-link>
          <router-link v-if="route.name !== 'register'" to="/register" class="btn">Register</router-link>
        </template>

        <!-- ✅ Mostrar navegación completa solo si hay token y sessionReady -->
        <template v-else-if="auth.sessionReady">
          <router-link to="/dashboard" class="btn">Dashboard</router-link>
          <router-link to="/projects" class="btn">Projects</router-link>
          <router-link to="/reference/create" class="btn">Reference</router-link>
          <button class="btn logout" @click="logout">Log out</button>
        </template>

        <!-- ❌ No mostrar nada si hay token pero sessionReady falló -->
        <!-- Puedes agregar trazabilidad aquí si lo deseas -->
      </nav>
    </header>

    <main class="main">
      <router-view :key="routeKey" />
    </main>

    <footer class="footer">
      <div class="footer-content">
        <h3>📦 ProjectPulse API</h3>
        <p class="description">
          Scalable backend for collaborative project and document management. Built with FastAPI, PostgreSQL, and AWS.
        </p>

        <div class="tech-stack">
          <span>🔧 Python 3.12</span>
          <span>⚡ FastAPI</span>
          <span>🗄️ PostgreSQL</span>
          <span>☁️ AWS S3</span>
          <span>📦 Docker</span>
          <span>🛠️ Terraform</span>
        </div>

        <p class="license">MIT License — Q4 2025</p>
        <p class="authors">Created by Carlos Felipe Cortés & Ivan Herrera</p>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { onMounted, watch, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../store/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const routeKey = computed(() => route.fullPath)

const logout = async () => {
  await auth.logout()
  router.push('/')
}

// ✅ Rehidrata sesión si hay token pero no hay usuario cargado
onMounted(() => {
  if (auth.token && !auth.user) {
    auth.fetchUser()
  }
})

// ✅ Observa cambios en el token para rehidratar si se asigna después
watch(
  () => auth.token,
  (token) => {
    if (token && !auth.user) {
      auth.fetchUser()
    }
  },
  { immediate: true }
)
</script>


<style scoped>
.layout {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background-color: #f9f9f9;
}

.nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 2rem;
  background-color: #ffffff;
  border-bottom: 1px solid #e0e0e0;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.03);
}

.logo {
  font-size: 1.4rem;
  font-weight: bold;
  color: #007bff;
  text-decoration: none;
}

.links {
  display: flex;
  gap: 1rem;
  align-items: center;
}

.btn {
  padding: 0.5rem 1rem;
  font-size: 0.95rem;
  border: none;
  border-radius: 6px;
  text-decoration: none;
  background-color: #007bff;
  color: white;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.btn:hover {
  background-color: #0056b3;
}

.logout {
  background-color: #dc3545;
}

.logout:hover {
  background-color: #c82333;
}

.main {
  flex: 1;
  padding: 2rem;
}

.footer {
  background-color: #1f1f1f;
  color: #e0e0e0;
  padding: 2rem;
  text-align: center;
  margin-top: auto;
}

.footer-content {
  max-width: 960px;
  margin: 0 auto;
}

.footer h3 {
  font-size: 1.2rem;
  margin-bottom: 0.5rem;
  color: #ffffff;
}

.description {
  font-size: 0.95rem;
  margin-bottom: 1rem;
  color: #cccccc;
}

.tech-stack {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
  font-size: 0.85rem;
  color: #bbbbbb;
}

.license {
  font-size: 0.8rem;
  color: #999;
  margin-top: 1rem;
}

.authors {
  font-size: 0.8rem;
  color: #999;
  margin-top: 0.3rem;
}
</style>
