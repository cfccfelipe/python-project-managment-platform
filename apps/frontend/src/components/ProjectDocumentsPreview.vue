<template>
    <h4 class="section-title">📄 Documents</h4>

    <ul v-if="visibleDocuments.length" class="document-list">
      <li
        v-for="doc in visibleDocuments.slice(0, 3)"
        :key="doc.document_id"
        class="document-item"
      >
        <button @click="downloadDocument(doc)" class="document-link">
          ⬇️ {{ doc.description || doc.filename }}
        </button>
      </li>
    </ul>

    <p v-else class="empty-state">
      🚫 No documents uploaded yet.
    </p>

</template>
<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '../store/auth'
import api from '../axios' // ✅ instancia con interceptor

const props = defineProps({
  documents: {
    type: Array,
    required: true,
  },
})

const route = useRoute()
const auth = useAuthStore()
const projectId = computed(() => route.params.id)

const visibleDocuments = computed(() =>
  props.documents.filter(d => !d.deleted_at)
)

async function downloadDocument(doc) {
  try {
    const res = await api.get(`/document/${doc.document_id}`, {
      responseType: 'blob',
    })

    const blob = new Blob([res.data])
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = doc.filename || 'document.pdf'
    link.click()
    URL.revokeObjectURL(link.href)
  } catch (err) {
    console.error('❌ Failed to download document:', err.response?.data || err.message)
    alert(err.response?.data?.detail || 'Failed to download document.')
  }
}
</script>


<style scoped>
.section {
  border-top: 1px solid #eee;
  padding-top: 1rem;
  margin-bottom: 1.5rem;
}

.section-title {
  font-size: 1.2rem;
  font-weight: 600;
  margin-bottom: 0.75rem;
}

.document-list {
  list-style: none;
  padding: 0;
  margin: 0 0 1rem 0;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.document-item {
  display: flex;
  align-items: center;
}

.document-link {
  background: none;
  border: none;
  color: #007bff;
  font-size: 0.95rem;
  cursor: pointer;
  text-align: left;
  padding: 0;
  transition: color 0.2s ease;
}

.document-link:hover {
  text-decoration: underline;
  color: #0056b3;
}

.empty-state {
  font-size: 0.95rem;
  color: #666;
  margin-bottom: 1rem;
}
</style>
