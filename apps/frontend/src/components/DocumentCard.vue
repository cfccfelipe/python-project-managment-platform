<template>
  <div v-if="!document.deleted_at" class="card">
    <div class="card-content">
      <h3 class="card-title">
        {{ document.description || document.filename || 'Untitled Document' }}
      </h3>

      <ul class="meta">
        <li><span class="label">Uploaded:</span> <span class="value">{{ formatDate(document.uploaded_at) }}</span></li>
        <li><span class="label">Version:</span> <span class="value">{{ document.version || '—' }}</span></li>
        <li><span class="label">Filetype:</span> <span class="value">{{ filetypeName }}</span></li>
        <li><span class="label">Priority:</span> <span class="value">{{ priorityName }}</span></li>
        <li><span class="label">Phase:</span> <span class="value">{{ phaseName }}</span></li>
        <li><span class="label">Storage:</span> <span class="value">{{ storageName }}</span></li>
      </ul>

      <div class="actions">
        <button @click="downloadDocument" class="btn view">⬇️ Download</button>
        <button @click="goToEdit" class="btn edit">✏️ Edit</button>
        <button @click="deleteDocument" class="btn delete">🗑️ Delete</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../store/auth'
import axios from 'axios'

const props = defineProps({
  document: Object,
  filetypeName: String,
  priorityName: String,
  phaseName: String,
  storageName: String,
})

const emit = defineEmits(['deleted'])
const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

function formatDate(dateStr) {
  const date = new Date(dateStr)
  return date.toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

async function downloadDocument() {
  try {
    const res = await axios.get(`/document/${props.document.document_id}`, {
      headers: {
        Authorization: `Bearer ${auth.token}`,
      },
      responseType: 'blob',
    })

    const blob = new Blob([res.data])
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = props.document.filename || 'document.pdf'
    link.click()
    URL.revokeObjectURL(link.href)
  } catch (err) {
    console.error('❌ Failed to download document:', err.response?.data || err.message)
    alert('Failed to download document.')
  }
}

function goToEdit() {
  router.push(`/project/${route.params.id}/documents/${props.document.document_id}/edit`)
}

async function deleteDocument() {
  const confirmDelete = confirm('⚠️ Are you sure you want to delete this document?')
  if (!confirmDelete) return

  try {
    await axios.delete(`/document/${props.document.document_id}`, {
      headers: {
        Authorization: `Bearer ${auth.token}`,
      },
    })
    emit('deleted', props.document.document_id)
  } catch (err) {
    console.error('❌ Failed to delete document:', err.response?.data || err.message)
    alert(err.response?.data?.detail || 'Failed to delete document.')
  }
}
</script>

<style scoped>
.card {
  display: flex;
  flex-direction: column;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  background-color: #fff;
  transition: transform 0.2s ease;
}

.card:hover {
  transform: translateY(-4px);
}

.card-content {
  padding: 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.card-title {
  font-size: 1.25rem;
  font-weight: 600;
  margin: 0;
  color: #333;
}

.meta {
  list-style: none;
  padding: 0;
  margin: 0.5rem 0;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.label {
  font-weight: 600;
  color: #555;
}

.value {
  color: #007bff;
}

.actions {
  display: flex;
  gap: 0.5rem;
  margin-top: auto;
}

.btn {
  font-size: 0.9rem;
  padding: 0.4rem 0.8rem;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  text-decoration: none;
  transition: background-color 0.2s ease;
}

.view {
  background-color: #17a2b8;
  color: white;
}

.edit {
  background-color: #ffc107;
  color: black;
}

.delete {
  background-color: #dc3545;
  color: white;
}

.btn:hover {
  opacity: 0.9;
}
</style>
