<template>
  <form @submit.prevent="login" class="login-form">
    <input v-model="email" placeholder="Email" />
    <input v-model="password" type="password" placeholder="Pasword" />
    <button>Enter</button>
    <p v-if="error" class="error">{{ error }}</p>
  </form>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'

const email = ref('')
const password = ref('')
const error = ref('')
const router = useRouter()
const auth = useAuthStore()

const login = async () => {
  error.value = ''
  if (!email.value || !password.value) {
    error.value = 'Email y contraseña son obligatorios'
    return
  }

  try {
    await auth.login(email.value, password.value)
    console.log('✅ Login exitoso, token:', auth.token)
  } catch (err) {
    error.value = err.response?.data?.detail || 'Credenciales inválidas o error de conexión'
    console.error('❌ Login error:', err.response?.data || err.message)
  }
}

// ✅ Redirige solo cuando la sesión esté lista
watch(
  () => auth.sessionReady,
  (ready) => {
    if (ready) {
      router.push('/dashboard')
    }
  }
)
</script>


<style scoped>
.login-form {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  max-width: 300px;
  margin: 2rem auto;
}

.error {
  color: red;
  margin-top: 0.5rem;
}
</style>

