<script setup>
import { onMounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const project = ref(null)
const loading = ref(true)
const error = ref(null)

onMounted(async () => {
  try {
    const res = await axios.get(`/project/${route.params.id}/info`, {
      headers: {
        Authorization: `Bearer ${auth.token}`,
      },
    })
    project.value = res.data

    const p = project.value
    if (!p.phase?.phase_name) p.phase = { phase_id: p.phase_id ?? 0, phase_name: 'Prototype' }
    if (!p.license?.license_name) p.license = { license_id: p.license_id ?? 0, license_name: 'MIT' }
    if (!p.priority?.priority_name) p.priority = { priority_id: p.priority_id ?? 0, priority_name: 'High' }

    p.tags = Array.isArray(p.tags) ? p.tags : [
      { tag_id: 1, tag_name: 'AI' },
      { tag_id: 2, tag_name: 'Open Source' }
    ]
    p.tech_stack = Array.isArray(p.tech_stack) ? p.tech_stack : [
      { tech_id: 1, tech_name: 'Python' },
      { tech_id: 2, tech_name: 'Vue.js' }
    ]
    p.features = Array.isArray(p.features) ? p.features : [
      { feature_id: 1, feature_name: 'Authentication' },
      { feature_id: 2, feature_name: 'Audit Trail' }
    ]
    p.documents = Array.isArray(p.documents) ? p.documents : [
      { document_id: 1, name: 'Architecture.pdf', url: 'https://example.com/architecture.pdf' },
      { document_id: 2, name: 'README.md', url: 'https://example.com/readme.md' }
    ]
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to load project.'
  } finally {
    loading.value = false
  }
})

const goBack = () => {
  router.push('/dashboard')
}

const phaseLabel = computed(() => project.value?.phase?.phase_name || '—')
const licenseLabel = computed(() => project.value?.license?.license_name || '—')
const priorityLabel = computed(() => project.value?.priority?.priority_name || '—')

const createdAt = computed(() =>
  project.value?.created_at ? new Date(project.value.created_at).toLocaleString() : '—'
)
const updatedAt = computed(() =>
  project.value?.updated_at ? new Date(project.value.updated_at).toLocaleString() : '—'
)
</script>

<template>
  <div class="page">
    <h2 class="page-title">Project Details</h2>

    <div v-if="loading" class="loading">Loading...</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else class="card">
      <div class="header">
        <img
          v-if="project.image_url"
          :src="project.image_url"
          alt="Project image"
          class="project-image"
        />
        <div class="info">
          <h3>{{ project.title }}</h3>
          <p class="description">{{ project.description || '—' }}</p>
          <ul class="meta">
            <li><strong>Phase:</strong> {{ phaseLabel }}</li>
            <li><strong>License:</strong> {{ licenseLabel }}</li>
            <li><strong>Priority:</strong> {{ priorityLabel }}</li>
            <li><strong>Created:</strong> {{ createdAt }}</li>
            <li><strong>Updated:</strong> {{ updatedAt }}</li>
          </ul>
        </div>
      </div>

      <div class="section">
        <h4>Endpoints</h4>
        <ul>
          <li v-for="(url, key) in project.endpoints" :key="key">
            <strong>{{ key }}:</strong>
            <a :href="url" target="_blank">{{ url }}</a>
          </li>
        </ul>
      </div>

      <div class="section">
        <h4>Settings</h4>
        <ul>
          <li v-for="(value, key) in project.settings" :key="key">
            <strong>{{ key }}:</strong> {{ value }}
          </li>
        </ul>
      </div>

      <div class="section">
        <h4>Features</h4>
        <ul class="badges">
          <li v-for="feature in project.features" :key="feature.feature_id">
            <span class="badge">{{ feature.feature_name }}</span>
          </li>
        </ul>
        <button class="btn add">➕ Add Feature</button>
      </div>

      <div class="section">
        <h4>Tech Stack</h4>
        <ul class="badges">
          <li v-for="tech in project.tech_stack" :key="tech.tech_id">
            <span class="badge">{{ tech.tech_name }}</span>
          </li>
        </ul>
        <button class="btn add">➕ Add Tech</button>
      </div>

      <div class="section">
        <h4>Tags</h4>
        <ul class="badges">
          <li v-for="tag in project.tags" :key="tag.tag_id">
            <span class="badge">{{ tag.tag_name }}</span>
          </li>
        </ul>
        <button class="btn add">➕ Add Tag</button>
      </div>

      <div class="section">
        <h4>Documents</h4>
        <ul>
          <li v-for="doc in project.documents" :key="doc.document_id">
            <a :href="doc.url" target="_blank">{{ doc.name }}</a>
          </li>
        </ul>
        <button class="btn add">➕ Add Document</button>
      </div>

      <div class="actions">
        <router-link :to="`/project/${project.project_id}/edit`" class="btn edit">✏️ Edit</router-link>
        <button @click="goBack" class="btn back">⬅️ Back</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page {
  max-width: 960px;
  margin: 2rem auto;
  padding: 1rem;
}

.page-title {
  text-align: center;
  font-size: 2rem;
  margin-bottom: 2rem;
}

.loading,
.error {
  text-align: center;
  font-size: 1.2rem;
  margin-top: 2rem;
}

.card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  padding: 2rem;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.header {
  display: flex;
  gap: 1.5rem;
}

.project-image {
  width: 240px;
  height: 180px;
  object-fit: cover;
  border-radius: 8px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
}

.info {
  flex: 1;
}

.description {
  margin: 0.5rem 0;
  color: #555;
}

.meta {
  list-style: none;
  padding: 0;
  margin: 0.5rem 0;
}

.meta li {
  margin-bottom: 0.4rem;
  font-size: 0.95rem;
}

.section {
  border-top: 1px solid #eee;
  padding-top: 1rem;
}

.section h4 {
  margin-bottom: 0.5rem;
  font-size: 1.1rem;
  color: #333;
}

.section ul {
  list-style: none;
  padding: 0;
  margin: 0.5rem 0;
}

.badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.badge {
  background-color: #007bff;
  color: white;
  padding: 0.3rem 0.6rem;
  border-radius: 4px;
  font-size: 0.85rem;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  margin-top: 2rem;
}

.btn {
  font-size: 0.9rem;
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

</style>
