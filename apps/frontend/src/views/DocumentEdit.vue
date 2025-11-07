<template>
  <div class="page">
    <h2>✏️ Edit Document:</h2>

    <form @submit.prevent="submitUpdate" class="form" v-if="loaded">
      <label>
        File:
        <input type="file" @change="handleFile" />
      </label>
      <p v-if="originalFilename" class="filename-preview">Last File: {{ originalFilename }}</p>
      <p v-if="filename" class="filename-preview">Current file selected: {{ filename }}</p>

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

      <div class="actions">
        <button type="submit" class="btn primary" :disabled="loading">
          💾 Save Changes & Reupload
        </button>
        <RouterLink :to="`/project/${projectId}/documents`" class="btn cancel">❌ Cancel</RouterLink>
      </div>

      <p v-if="loading" class="loading">Uploading document...</p>
    </form>

    <div v-else class="loading">Loading document...</div>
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

const documentId = Number(route.params.documentId)
const projectId = route.params.id

const file = ref(null)
const filename = ref('')
const originalFilename = ref('')
const description = ref('')
const phase_id = ref(null)
const priority_id = ref(null)
const error = ref(null)
const loaded = ref(false)
const loading = ref(false)

function handleFile(e) {
  const selected = e.target.files[0]
  if (!selected) return

  if (!selected.type.startsWith('application/') && !selected.type.startsWith('image/')) {
    error.value = 'Unsupported file type.'
    return
  }

  file.value = selected
  filename.value = selected.name

  if (!description.value) {
    description.value = selected.name
  }
}

onMounted(async () => {
  try {
    if (reference.phases.length === 0 || reference.priorities.length === 0) {
      await reference.fetchAll()
    }

    const res = await api.get(`/project/${projectId}/documents`)
    const docList = Array.isArray(res.data.documents) ? res.data.documents : res.data
    const doc = docList.find(d => d.document_id === documentId)

    if (!doc) {
      error.value = 'Document not found.'
      return
    }

    originalFilename.value = doc.filename ?? 'Untitled'
    filename.value = doc.filename ?? 'Untitled'
    description.value = doc.description ?? ''
    phase_id.value = doc.phase_id ?? null
    priority_id.value = doc.priority_id ?? null
    loaded.value = true
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to load document.'
  }
})

async function submitUpdate() {
  error.value = null
  loading.value = true

  try {
    if (!filename.value) {
      error.value = 'Filename is required.'
      return
    }

    const formData = new FormData()
    if (file.value) {
      formData.append('file', file.value)
    } else {
      formData.append('file', new Blob([], { type: 'application/octet-stream' }), '')
    }

    formData.append('filename', filename.value)
    formData.append('description', description.value ?? '')
    formData.append('phase_id', phase_id.value ?? '')
    formData.append('priority_id', priority_id.value ?? '')

    const res = await api.put(`/document/${documentId}`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })

    if (res.status === 200) {
      router.push(`/project/${projectId}/documents`)
    } else {
      error.value = `Unexpected response: ${res.status}`
    }
  } catch (err) {
    error.value = err.response?.data?.detail || 'Update failed.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.page {
  max-width: 640px;
  margin: 2rem auto;
  padding: 1rem;
}
.filename-preview {
  font-size: 0.9rem;
  color: #666;
  margin-bottom: 0.5rem;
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
  flex-wrap: wrap;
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
.loading {
  text-align: center;
  font-size: 1.2rem;
  margin-top: 1rem;
}
.error {
  color: red;
  margin-top: 1rem;
}
</style>
