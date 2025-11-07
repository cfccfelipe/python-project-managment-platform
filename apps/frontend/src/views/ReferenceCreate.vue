<template>
  <div class="reference-create">
    <header class="header">
      <h2>Create Reference</h2>
      <p class="subtitle">Select a reference type and fill in the fields</p>
    </header>

    <section class="form-section">
      <div class="form-group">
        <label for="type">Reference Type</label>
        <select v-model="selectedType" id="type">
          <option disabled value="">Select type</option>
          <option v-for="type in referenceTypes" :key="type" :value="type">
            {{ type }}
          </option>
        </select>
      </div>

      <div v-if="selectedType" class="type-preview">
        <h3 class="type-title">🧩 Selected Type: <span>{{ selectedType }}</span></h3>
      </div>

      <ReferenceForm
        v-if="selectedType"
        :type="selectedType"
        :fields="fieldsForType"
        @success="handleSuccess"
        @error="handleError"
      />

      <section v-if="selectedType && currentList.length" class="reference-list">
        <h4>📋 Existing {{ selectedType }}</h4>
        <ul>
          <li v-for="item in currentList" :key="JSON.stringify(item)">
            <span v-if="item.phase_name">{{ item.phase_name }} — {{ item.description || 'No description' }}</span>
            <span v-else-if="item.license_name">{{ item.license_name }} — {{ item.description || 'No description' }}</span>
            <span v-else-if="item.priority_name">{{ item.priority_name }}</span>
            <span v-else-if="item.feature">{{ item.feature }}</span>
            <span v-else-if="item.technology">{{ item.technology }}</span>
            <span v-else-if="item.tag">{{ item.tag }} ({{ item.category }})</span>
            <span v-else-if="item.extension">{{ item.extension }} — {{ item.mime_type }}</span>
            <span v-else-if="item.provider">{{ item.provider }} — {{ item.location }}</span>
            <span v-else-if="item.role">{{ item.role }} — {{ item.capabilities }}</span>
          </li>
        </ul>
      </section>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import ReferenceForm from '../components/ReferenceForm.vue'
import { useReferenceStore } from '../store/reference'
import { useAuthStore } from '../store/auth'

const reference = useReferenceStore()
const auth = useAuthStore()
const selectedType = ref('')

const referenceTypes = [
  'phases', 'licenses', 'priorities', 'features', 'techstack',
  'tags', 'filetypes', 'storageoptions', 'accessroles',
]

const typeMap = Object.fromEntries(referenceTypes.map(t => [t, t]))

const fieldMap = {
  phases: [
    { name: 'phase_name', label: 'Phase Name' },
    { name: 'description', label: 'Description' },
  ],
  licenses: [
    { name: 'license_name', label: 'License Name' },
    { name: 'description', label: 'Description' },
  ],
  priorities: [{ name: 'priority_name', label: 'Priority Name' }],
  features: [{ name: 'feature', label: 'Feature' }],
  techstack: [{ name: 'technology', label: 'Technology' }],
  tags: [
    { name: 'tag', label: 'Tag' },
    { name: 'category', label: 'Category' },
  ],
  filetypes: [
    { name: 'extension', label: 'Extension' },
    { name: 'mime_type', label: 'MIME Type' },
    { name: 'description', label: 'Description' },
  ],
  storageoptions: [
    { name: 'provider', label: 'Provider' },
    { name: 'location', label: 'Location' },
    { name: 'retention_policy', label: 'Retention Policy' },
  ],
  accessroles: [
    { name: 'role', label: 'Role' },
    { name: 'capabilities', label: 'Capabilities' },
  ],
}

const fieldsForType = computed(() => fieldMap[selectedType.value] || [])
const currentList = computed(() => {
  const key = typeMap[selectedType.value]
  return key ? reference[key] || [] : []
})

// ✅ Rehidrata si el token existe pero el usuario no está cargado
onMounted(() => {
  if (auth.token && !auth.user) {
    auth.fetchUser()
  }
})

// ✅ Espera sesión lista para cargar referencias
watch(
  () => auth.sessionReady,
  (ready) => {
    if (ready) {
      reference.fetchAll()
    }
  },
  { immediate: true }
)

const handleSuccess = type => {
  console.log(`✅ Created ${type} successfully`)
}

const handleError = message => {
  console.warn(`❌ Reference creation failed: ${message}`)
}
</script>

<style scoped>
.reference-create {
  max-width: 700px;
  margin: 2rem auto;
  padding: 2rem;
  background: #ffffff;
  border-radius: 10px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.header {
  text-align: center;
  margin-bottom: 1.5rem;
}

.header h2 {
  font-size: 2rem;
  margin-bottom: 0.3rem;
}

.subtitle {
  font-size: 1rem;
  color: #666;
}

.form-section {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.form-group {
  display: flex;
  flex-direction: column;
}

label {
  font-weight: 600;
  margin-bottom: 0.4rem;
}

select {
  padding: 0.6rem;
  font-size: 1rem;
  border-radius: 6px;
  border: 1px solid #ccc;
  background-color: #fdfdfd;
}

select:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 0 2px rgba(0, 123, 255, 0.15);
}

.type-preview {
  text-align: center;
  margin-top: -1rem;
}

.type-title {
  font-size: 1.2rem;
  color: #333;
}

.type-title span {
  color: #007bff;
  font-weight: 600;
  text-transform: capitalize;
}

.reference-list {
  margin-top: 2rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.reference-list h4 {
  font-size: 1.1rem;
  margin-bottom: 0.5rem;
  color: #007bff;
}

.reference-list ul {
  list-style: none;
  padding-left: 0;
}

.reference-list li {
  padding: 0.3rem 0;
  font-size: 0.95rem;
  color: #444;
}
</style>
