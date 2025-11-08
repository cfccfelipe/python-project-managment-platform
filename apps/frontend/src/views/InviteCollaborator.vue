<template>
  <div class="page">
    <h2 class="page-title">🤝 Invite Collaborator</h2>

    <div v-if="error" class="error">{{ error }}</div>

    <form @submit.prevent="submitInvite" class="form">
      <label>
        User ID:
        <input v-model="userId" type="number" required />
      </label>

      <label>
        Role:
        <select v-model="role" required>
          <option value="">Select role</option>
          <option value="viewer">Viewer</option>
          <option value="editor">Editor</option>
        </select>
      </label>

      <button type="submit" class="btn submit">📨 Send Invitation</button>
      <button type="button" class="btn back" @click="goBack">⬅️ Back to Project</button>
    </form>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'
import api from '../axios' // ✅ instancia con interceptor

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const userId = ref('')
const role = ref('')
const error = ref(null)

const submitInvite = async () => {
  error.value = null
  try {
    await api.post(`/project/${route.params.id}/invite`, {
      user_id: Number(userId.value),
      role: role.value,
    })

    router.push({ name: 'project-detail', params: { id: route.params.id } })
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to send invitation.'
    console.error('❌ Error al invitar:', err.response?.data || err.message)
  }
}

const goBack = () => {
  router.push({ name: 'project-detail', params: { id: route.params.id } })
}
</script>


<style>
.page-title {
  margin-bottom: 1.5rem;
  font-size: 1.8rem;
  color: #2c3e50;
}

.form {
  max-width: 400px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.form label {
  display: flex;
  flex-direction: column;
  font-weight: 500;
  color: #333;
}

.form input,
.form select {
  padding: 0.5rem;
  border: 1px solid #ccc;
  border-radius: 4px;
  margin-top: 0.25rem;
}

.btn.submit {
  background-color: #2ecc71;
  color: white;
  border: none;
  padding: 0.6rem 1rem;
  border-radius: 4px;
  cursor: pointer;
}

.btn.back {
  background-color: #bdc3c7;
  color: #2c3e50;
  border: none;
  padding: 0.6rem 1rem;
  border-radius: 4px;
  cursor: pointer;
}

.error {
  color: #e74c3c;
  font-weight: bold;
  margin-bottom: 1rem;
}
</style>
