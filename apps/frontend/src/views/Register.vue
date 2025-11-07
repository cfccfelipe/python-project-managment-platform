<template>
  <form @submit.prevent="register" class="register-form">
    <h2>New account</h2>
    <input v-model="name" placeholder="Name" />
    <input v-model="email" placeholder="Email" type="email" />
    <input v-model="password" type="password" placeholder="Password" />
    <button>Sign up</button>
    <p v-if="error" class="error">{{ error }}</p>
  </form>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../axios' // ✅ instancia con interceptor

const name = ref('')
const email = ref('')
const password = ref('')
const error = ref('')
const router = useRouter()

const register = async () => {
  error.value = ''
  if (!name.value || !email.value || !password.value) {
    error.value = 'Todos los campos son obligatorios'
    return
  }

  try {
    await api.post('/auth/register', {
      name: name.value,
      email: email.value,
      password: password.value,
    })

    router.push('/login')
  } catch (err) {
    error.value = err.response?.data?.detail || 'Error desconocido'
    console.error('❌ Registro fallido:', err.response?.data || err.message)
  }
}
</script>

<style scoped>
.register-form {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  max-width: 320px;
  margin: 2rem auto;
  padding: 1rem;
  border: 1px solid #ccc;
  border-radius: 8px;
  background-color: #fafafa;
}

.register-form input {
  padding: 0.5rem;
  font-size: 1rem;
}

.register-form button {
  padding: 0.5rem;
  font-size: 1rem;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.register-form button:hover {
  background-color: #0056b3;
}

.error {
  color: red;
  font-size: 0.9rem;
}
</style>
