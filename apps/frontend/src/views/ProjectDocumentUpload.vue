<template>
  <div class="page">
    <h2>📤 Upload Document</h2>

    <form @submit.prevent="submitDocument" class="form">
      <label>
        File:
        <input type="file" @change="handleFile" required />
      </label>

      <label>
        Filename:
        <input v-model="filename" type="text" required />
      </label>

      <label>
        Alternative Name:
        <textarea v-model="description" placeholder="Optional description" />
      </label>

      <label>
        Phase:
        <select v-model="phase_id">
          <option :value="null">—</option>
          <option v-for="p in reference.phases" :key="p.phase_id" :value="p.phase_id">
            {{ p.phase_name }}
          </option>
        </select>
      </label>

      <label>
        Priority:
        <select v-model="priority_id">
          <option :value="null">—</option>
          <option v-for="p in reference.priorities" :key="p.priority_id" :value="p.priority_id">
            {{ p.priority_name }}
          </option>
        </select>
      </label>

      <label>
        Filetype:
        <select v-model="filetype_id">
          <option :value="null">—</option>
          <option v-for="f in reference.filetypes" :key="f.filetype_id" :value="f.filetype_id">
            {{ f.extension }} ({{ f.mime_type }})
          </option>
        </select>
      </label>

      <label>
        Storage:
        <select v-model="storage_id">
          <option :value="null">—</option>
          <option v-for="s in reference.storageoptions" :key="s.storage_id" :value="s.storage_id">
            {{ s.provider }} — {{ s.location }}
          </option>
        </select>
      </label>

      <div class="actions">
        <button type="submit" class="btn primary">📤 Upload</button>
        <RouterLink :to="`/project/${projectId}/documents`" class="btn cancel">❌ Cancel</RouterLink>
      </div>
    </form>

    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'
import { useReferenceStore } from '../store/reference'
import api from '../axios' // ✅ instancia con interceptor

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const reference = useReferenceStore()
const projectId = route.params.id

const file = ref(null)
const filename = ref('')
const description = ref('')
const phase_id = ref(null)
const priority_id = ref(null)
const filetype_id = ref(null)
const storage_id = ref(null)
const error = ref(null)

onMounted(() => {
  if (
    reference.phases.length === 0 ||
    reference.priorities.length === 0 ||
    reference.filetypes.length === 0 ||
    reference.storageoptions.length === 0
  ) {
    reference.fetchAll()
  }
})

function handleFile(e) {
  file.value = e.target.files[0]
  filename.value = file.value?.name || ''
}

async function submitDocument() {
  error.value = null

  const formData = new FormData()
  formData.append('file', file.value)
  formData.append('filename', filename.value)
  formData.append('description', description.value)
  formData.append('phase_id', phase_id.value)
  formData.append('priority_id', priority_id.value)
  formData.append('filetype_id', filetype_id.value)
  formData.append('storage_id', storage_id.value)
  formData.append('custom_properties', JSON.stringify({ source: 'upload' }))

  try {
    const res = await api.post(`/project/${projectId}/documents`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })

    if (res.status === 201) {
      router.push(`/project/${projectId}/documents`)
    } else {
      error.value = `Unexpected response: ${res.status}`
    }
  } catch (err) {
    error.value =
      err.response?.data?.detail ||
      err.message ||
      'Upload failed due to an unknown error.'
    console.error('❌ Error al subir documento:', err.response?.data || err.message)
  }
}
</script>


<style scoped>
.page {
  max-width: 640px;
  margin: 2rem auto;
  padding: 1rem;
}
.form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
label {
  display: flex;
  flex-direction: column;
  font-weight: bold;
}
input,
textarea,
select {
  margin-top: 0.3rem;
  padding: 0.5rem;
  font-size: 1rem;
}
.actions {
  display: flex;
  gap: 1rem;
  margin-top: 1rem;
}
.btn {
  padding: 0.5rem 1rem;
  font-weight: bold;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  text-decoration: none;
}
.primary {
  background-color: #007bff;
  color: white;
}
.cancel {
  background-color: #6c757d;
  color: white;
}
.error {
  color: red;
  margin-top: 1rem;
}
</style>
