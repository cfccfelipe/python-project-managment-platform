<template>
  <div class="document-list">
    <header class="header">
      <h2>All Documents</h2>
      <p class="session-status">📄 Viewing documents for this project</p>
    </header>

    <section class="filters">
      <div class="filter-group">
        <div class="filter">
          <label>Filetype</label>
          <select v-model.number="filters.filetype">
            <option value="">All</option>
            <option
              v-for="f in reference.filetypes"
              :key="f.filetype_id"
              :value="f.filetype_id"
            >
              {{ f.extension }} ({{ f.mime_type }})
            </option>
          </select>
        </div>

        <div class="filter">
          <label>Priority</label>
          <select v-model.number="filters.priority">
            <option value="">All</option>
            <option
              v-for="p in reference.priorities"
              :key="p.priority_id"
              :value="p.priority_id"
            >
              {{ p.priority_name }}
            </option>
          </select>
        </div>

        <div class="filter">
          <label>Phase</label>
          <select v-model.number="filters.phase">
            <option value="">All</option>
            <option
              v-for="ph in reference.phases"
              :key="ph.phase_id"
              :value="ph.phase_id"
            >
              {{ ph.phase_name }}
            </option>
          </select>
        </div>

        <div class="filter">
          <label>Storage</label>
          <select v-model.number="filters.storage">
            <option value="">All</option>
            <option
              v-for="s in reference.storageoptions"
              :key="s.storage_id"
              :value="s.storage_id"
            >
              {{ s.provider }} — {{ s.location }}
            </option>
          </select>
        </div>
      </div>
    </section>
    <div class="actions">
      <RouterLink :to="`/project/${projectId}/documents/upload`" class="btn">
        ➕ Upload Document
      </RouterLink>
      <RouterLink to="/projects/new" class="btn secondary">
        ➕ Create New Project
      </RouterLink>
      <RouterLink :to="`/project/${projectId}/info`" class="btn back">
          🔙 Back to Project
      </RouterLink>
    </div>
    <section class="document-grid">
      <h3>Documents <span class="subtitle">(filtered by criteria)</span></h3>
      <div class="grid">
        <DocumentCard
          v-for="doc in filteredDocuments"
          :key="doc.document_id"
          :document="doc"
          :priorityName="reference.priorities.find(p => p.priority_id === doc.priority_id)?.priority_name"
          :filetypeName="reference.filetypes.find(f => f.filetype_id === doc.filetype_id)?.extension"
          :phaseName="reference.phases.find(ph => ph.phase_id === doc.phase_id)?.phase_name"
          :storageName="reference.storageoptions.find(s => s.storage_id === doc.storage_id)?.provider"
          @deleted="markDeleted"
        />
      </div>
    </section>

  </div>
</template>

<script setup>
import { reactive, computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'
import { useAuthStore } from '../store/auth'
import { useReferenceStore } from '../store/reference'
import DocumentCard from '../components/DocumentCard.vue'

const route = useRoute()
const auth = useAuthStore()
const reference = useReferenceStore()
const documents = ref([])
const projectId = route.params.id

const filters = reactive({
  filetype: '',
  priority: '',
  phase: '',
  storage: '',
})

onMounted(async () => {
  try {
    await reference.fetchAll()

    if (!projectId || typeof projectId !== 'string') {
      console.warn('Invalid project ID')
      return
    }

    const res = await axios.get(`/project/${projectId}/documents`, {
      headers: {
        Authorization: `Bearer ${auth.token}`,
      },
    })

    documents.value = Array.isArray(res.data.documents)
      ? res.data.documents
      : Array.isArray(res.data)
        ? res.data
        : []
  } catch (err) {
    console.error('❌ Failed to load documents:', err)
    documents.value = []
  }
})

function markDeleted(id) {
  documents.value = documents.value.map(doc =>
    doc.document_id === id ? { ...doc, deleted_at: new Date().toISOString() } : doc
  )
}

const filteredDocuments = computed(() => {
  return documents.value.filter(d => {
    if (d.deleted_at) return false
    const matchFiletype = !filters.filetype || d.filetype_id === filters.filetype
    const matchPriority = !filters.priority || d.priority_id === filters.priority
    const matchPhase = !filters.phase || d.phase_id === filters.phase
    const matchStorage = !filters.storage || d.storage_id === filters.storage
    return matchFiletype && matchPriority && matchPhase && matchStorage
  })
})
</script>

<style scoped>
.document-list {
  max-width: 1200px;
  margin: 2rem auto;
  padding: 1rem;
}

.header {
  text-align: center;
  margin-bottom: 2rem;
}

.header h2 {
  font-size: 2rem;
  margin-bottom: 0.5rem;
}

.session-status {
  font-size: 1rem;
  color: #007bff;
}

.filters {
  margin-bottom: 2rem;
  background: #f8f9fa;
  padding: 1rem 2rem;
  border-radius: 8px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
}

.filter-group {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 2rem;
}

.filter {
  display: flex;
  flex-direction: column;
  min-width: 200px;
}

label {
  font-weight: bold;
  margin-bottom: 0.3rem;
  font-size: 0.95rem;
}

select {
  padding: 0.5rem;
  font-size: 1rem;
  border-radius: 6px;
  border: 1px solid #ccc;
  background-color: white;
}

.document-grid h3 {
  font-size: 1.4rem;
  margin-bottom: 1rem;
  text-align: center;
}

.subtitle {
  font-size: 0.9rem;
  color: #666;
  margin-left: 0.5rem;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 1.5rem;
}

.actions {
  margin-top: 2rem;
  display: flex;
  justify-content: center;
  gap: 1rem;
}

.btn {
  font-size: 0.95rem;
  padding: 0.6rem 1.2rem;
  border-radius: 6px;
  background-color: #007bff;
  color: white;
  text-decoration: none;
  font-weight: bold;
}

.btn.secondary {
  background-color: #6c757d;
}
.btn.back {
  background-color: #6c757d;
  color: white;
}

</style>
