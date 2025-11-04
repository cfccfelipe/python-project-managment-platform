<script setup>
import { reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'
import { useReferenceStore } from '../store/reference'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const reference = useReferenceStore()

const form = reactive({
  title: '',
  description: '',
  endpoints: { api: '' },
  settings: { theme: '' },
  image_url: '',
  phase_id: null,
  license_id: null,
  priority_id: null,
})

onMounted(async () => {
  reference.fetchAll()
  try {
    const res = await axios.get(`/project/${route.params.id}/info`, {
      headers: {
        Authorization: `Bearer ${auth.token}`,
      },
    })
    Object.assign(form, res.data)
  } catch (err) {
    console.error('Failed to load project:', err.response?.data || err.message)
    alert('Error loading project.')
  }
})

const submit = async () => {
  const payload = { ...form }

  if (!payload.description) payload.description = null
  if (!payload.endpoints?.api) payload.endpoints = null
  if (!payload.settings?.theme) payload.settings = null
  if (!payload.image_url) payload.image_url = null

  try {
    await axios.put(`/project/${route.params.id}/info`, payload, {
      headers: {
        Authorization: `Bearer ${auth.token}`,
      },
    })
    alert('Project updated!')
    router.push('/dashboard')
  } catch (err) {
    console.error('Update failed:', err.response?.data || err.message)
    alert('Failed to update project.')
  }
}
</script>

<template>
  <form @submit.prevent="submit">
    <h2>Edit Project</h2>

    <label>Title</label>
    <input v-model="form.title" required />

    <label>Description</label>
    <textarea v-model="form.description" />

    <label>API Endpoint</label>
    <input v-model="form.endpoints.api" type="url" />

    <label>Theme</label>
    <input v-model="form.settings.theme" />

    <label>Image URL</label>
    <input v-model="form.image_url" type="url" />

    <label>Phase</label>
    <select v-model.number="form.phase_id">
      <option v-for="p in reference.phases" :key="p.phase_id" :value="p.phase_id">
        {{ p.phase_name }}
      </option>
    </select>

    <label>License</label>
    <select v-model.number="form.license_id">
      <option v-for="l in reference.licenses" :key="l.license_id" :value="l.license_id">
        {{ l.license_name }}
      </option>
    </select>

    <label>Priority</label>
    <select v-model.number="form.priority_id">
      <option v-for="p in reference.priorities" :key="p.priority_id" :value="p.priority_id">
        {{ p.priority_name }}
      </option>
    </select>

    <button type="submit">Update Project</button>
  </form>
</template>

<style scoped>
form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  max-width: 600px;
  margin: auto;
}

label {
  font-weight: bold;
}

input,
textarea,
select {
  padding: 0.5rem;
  font-size: 1rem;
}

button {
  padding: 0.75rem;
  font-size: 1rem;
  background-color: #28a745;
  color: white;
  border: none;
  cursor: pointer;
}
</style>
