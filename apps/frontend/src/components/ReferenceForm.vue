<template>
  <form @submit.prevent="handleSubmit" class="form-fields">
    <div v-for="field in fields" :key="field.name" class="form-group">
      <label :for="field.name">{{ field.label }}</label>
      <input
        :id="field.name"
        v-model="form[field.name]"
        :type="field.type || 'text'"
        :placeholder="field.placeholder || ''"
        required
      />
    </div>

    <button type="submit" class="btn primary" :disabled="isSubmitting">
      ➕ Create {{ type }}
    </button>

    <p v-if="successMessage" class="success">{{ successMessage }}</p>
    <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
  </form>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import api from '../axios' // ✅ instancia con interceptor

const props = defineProps({
  type: String,
  fields: Array,
})

const emit = defineEmits(['success', 'error'])

const router = useRouter()
const form = reactive({})
const successMessage = ref('')
const errorMessage = ref('')
const isSubmitting = ref(false)

const typeMap = {
  phases: 'phases',
  licenses: 'licenses',
  priorities: 'priorities',
  features: 'features',
  techstack: 'techstack',
  tags: 'tags',
  filetypes: 'filetypes',
  storageoptions: 'storageoptions',
  accessroles: 'accessroles',
}

watch(() => props.fields, fields => {
  fields.forEach(field => {
    form[field.name] = ''
  })
})

const handleSubmit = async () => {
  if (isSubmitting.value) return
  isSubmitting.value = true
  successMessage.value = ''
  errorMessage.value = ''

  try {
    const payload = {}
    props.fields.forEach(field => {
      payload[field.name] = form[field.name]
    })

    const endpoint = typeMap[props.type] || props.type
    const res = await api.post(`/reference/${endpoint}`, payload)

    console.log('✅ Referencia creada:', res.data)
    successMessage.value = `✅ ${props.type} created successfully`
    emit('success', props.type)

    setTimeout(() => router.push('/dashboard'), 1000)
  } catch (err) {
    console.error('❌ Error al crear referencia:', err.response?.data || err.message)
    errorMessage.value = `❌ Error: ${err.response?.data?.detail || 'Failed to create'}`
    emit('error', errorMessage.value)
  } finally {
    isSubmitting.value = false
  }
}
</script>

<style scoped>
.form-fields {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.form-group {
  display: flex;
  flex-direction: column;
}

label {
  font-weight: 600;
  margin-bottom: 0.4rem;
}

input {
  padding: 0.6rem;
  font-size: 1rem;
  border-radius: 6px;
  border: 1px solid #ccc;
  background-color: #fdfdfd;
}

input:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 0 2px rgba(0, 123, 255, 0.15);
}

.btn {
  padding: 0.7rem 1.4rem;
  font-size: 1rem;
  border: none;
  border-radius: 6px;
  background-color: #007bff;
  color: white;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.btn:hover {
  background-color: #0056b3;
}

.btn:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.success {
  color: #28a745;
  font-weight: 600;
  text-align: center;
}

.error {
  color: #dc3545;
  font-weight: 600;
  text-align: center;
}
</style>
