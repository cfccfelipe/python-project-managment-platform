<template>
  <div class="project-form">
    <form @submit.prevent="submit">
      <label>Title</label>
      <input v-model="form.title" required />

      <label>Description</label>
      <textarea v-model="form.description" />

      <label>API Endpoint</label>
      <input v-model="form.endpoints.api" type="url" />

      <label>Docs URL</label>
      <input v-model="form.endpoints.docs" type="url" />

      <label>Healthcheck URL</label>
      <input v-model="form.endpoints.healthcheck" type="url" />

      <label>Frontend URL</label>
      <input v-model="form.endpoints.frontend" type="url" />

      <label>Database URL</label>
      <input v-model="form.endpoints.database" type="url" />

      <label>Image URL</label>
      <input v-model="form.image_url" type="url" />

      <label>Theme</label>
      <input v-model="form.settings.theme" />

      <label>Color Scheme</label>
      <input v-model="form.settings.color_scheme" />

      <label>Language</label>
      <input v-model="form.settings.language" />

      <label>Visibility</label>
      <select v-model="form.settings.visibility">
        <option value="public">Public</option>
        <option value="private">Private</option>
      </select>

      <label>Phase</label>
      <select v-model.number="form.phase_id">
        <option disabled value="">Select Phase</option>
        <option v-for="p in reference.phases" :key="p.phase_id" :value="p.phase_id">
          {{ p.phase_name }}
        </option>
      </select>
      <div v-if="form.phase_id" class="selected-ref">
        Selected Phase: <strong>{{ selectedPhase?.phase_name }}</strong>
      </div>

      <label>License</label>
      <select v-model.number="form.license_id">
        <option disabled value="">Select License</option>
        <option v-for="l in reference.licenses" :key="l.license_id" :value="l.license_id">
          {{ l.license_name }}
        </option>
      </select>
      <div v-if="form.license_id" class="selected-ref">
        Selected License: <strong>{{ selectedLicense?.license_name }}</strong>
      </div>

      <label>Priority</label>
      <select v-model.number="form.priority_id">
        <option disabled value="">Select Priority</option>
        <option v-for="p in reference.priorities" :key="p.priority_id" :value="p.priority_id">
          {{ p.priority_name }}
        </option>
      </select>
      <div v-if="form.priority_id" class="selected-ref">
        Selected Priority: <strong>{{ selectedPriority?.priority_name }}</strong>
      </div>

      <button type="submit">Create Project</button>
    </form>

    <section class="reference-list" v-if="reference.phases.length || reference.licenses.length || reference.priorities.length">
      <h3>📚 Available References</h3>

      <div class="reference-group">
        <h4>Phases</h4>
        <ul>
          <li v-for="p in reference.phases" :key="p.phase_id">
            <strong>{{ p.phase_name }}</strong> — {{ p.description || 'No description' }}
          </li>
        </ul>
      </div>

      <div class="reference-group">
        <h4>Licenses</h4>
        <ul>
          <li v-for="l in reference.licenses" :key="l.license_id">
            <strong>{{ l.license_name }}</strong> — {{ l.description || 'No description' }}
          </li>
        </ul>
      </div>

      <div class="reference-group">
        <h4>Priorities</h4>
        <ul>
          <li v-for="p in reference.priorities" :key="p.priority_id">
            <strong>{{ p.priority_name }}</strong>
          </li>
        </ul>
      </div>
    </section>
  </div>
</template>

<script setup>
import { reactive, onMounted, computed } from 'vue'
import { useReferenceStore } from '../store/reference'
import { useAuthStore } from '../store/auth'
import { useRouter } from 'vue-router'
import api from '../axios' // ✅ instancia con interceptor

const reference = useReferenceStore()
const auth = useAuthStore()
const router = useRouter()

const form = reactive({
  title: '',
  description: '',
  endpoints: {
    api: '',
    docs: '',
    healthcheck: '',
    frontend: '',
    database: '',
  },
  image_url: '',
  settings: {
    theme: '',
    color_scheme: '',
    language: '',
    visibility: 'public',
  },
  phase_id: null,
  license_id: null,
  priority_id: null,
})

onMounted(() => {
  reference.fetchAll()
})

const selectedPhase = computed(() =>
  reference.phases.find(p => p.phase_id === form.phase_id)
)

const selectedLicense = computed(() =>
  reference.licenses.find(l => l.license_id === form.license_id)
)

const selectedPriority = computed(() =>
  reference.priorities.find(p => p.priority_id === form.priority_id)
)

const submit = async () => {
  const payload = JSON.parse(JSON.stringify(form))

  if (!payload.description) payload.description = null
  if (!payload.image_url) payload.image_url = null

  const e = payload.endpoints
  if (!e.api && !e.docs && !e.healthcheck && !e.frontend && !e.database) {
    payload.endpoints = null
  }

  const s = payload.settings
  if (!s.theme && !s.color_scheme && !s.language && !s.visibility) {
    payload.settings = null
  }

  try {
    const res = await api.post('/projects', payload)
    console.log('✅ Proyecto creado:', res.data)
    alert('Project created!')
    router.push('/dashboard')
  } catch (err) {
    console.error('❌ Error al crear proyecto:', err.response?.data || err.message)
    alert(err.response?.data?.detail || 'Failed to create project.')
  }
}
</script>

<style scoped>
.project-form {
  max-width: 800px;
  margin: auto;
  padding: 2rem;
}

form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  background: #fff;
  padding: 2rem;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

label {
  font-weight: bold;
  margin-bottom: 0.3rem;
}

input,
textarea,
select {
  padding: 0.5rem;
  font-size: 1rem;
  border: 1px solid #ccc;
  border-radius: 6px;
  background-color: #fdfdfd;
}

button {
  padding: 0.75rem;
  font-size: 1rem;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  margin-top: 1rem;
}

button:hover {
  background-color: #0056b3;
}

.selected-ref {
  font-size: 0.95rem;
  color: #333;
  margin-top: -0.5rem;
  margin-bottom: 1rem;
}

.reference-list {
  margin-top: 3rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.reference-list h3 {
  font-size: 1.3rem;
  margin-bottom: 1rem;
  color: #333;
  text-align: center;
}

.reference-group {
  margin-bottom: 1.5rem;
}

.reference-group h4 {
  font-size: 1.1rem;
  margin-bottom: 0.5rem;
  color: #007bff;
}

.reference-group ul {
  list-style: none;
  padding-left: 0;
}

.reference-group li {
  padding: 0.3rem 0;
  font-size: 0.95rem;
  color: #444;
}
</style>
