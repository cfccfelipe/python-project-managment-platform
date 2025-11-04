<template>
  <div class="card">
    <div class="image-wrapper" v-if="project.image_url">
      <img :src="project.image_url" alt="Project image" class="card-image" />
    </div>

    <div class="card-content">
      <h3 class="card-title">{{ project.title }}</h3>
      <p v-if="project.description" class="card-description">{{ project.description }}</p>

      <ul class="meta">
        <li><span class="label">Priority:</span> <span class="value">{{ priorityLabel }}</span></li>
        <li><span class="label">Phase:</span> <span class="value">{{ phaseLabel }}</span></li>
        <li><span class="label">License:</span> <span class="value">{{ licenseLabel }}</span></li>
      </ul>

      <div class="actions">
        <router-link :to="`/project/${project.project_id}/info`" class="btn view">
          🔍 View
        </router-link>
        <router-link :to="`/project/${project.project_id}/edit`" class="btn edit">
          ✏️ Edit
        </router-link>
        <button @click="deleteProject" class="btn delete">
          🗑️ Delete
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useAuthStore } from '../store/auth'
import axios from 'axios'

const props = defineProps({
  project: Object,
  phaseName: String,
  licenseName: String,
  priorityName: String,
})

const emit = defineEmits(['deleted'])
const auth = useAuthStore()

const deleteProject = async () => {
  try {
    await axios.delete(`/project/${props.project.project_id}`, {
      headers: {
        Authorization: `Bearer ${auth.token}`,
      },
    })
    emit('deleted')
  } catch (err) {
    console.error('Delete failed:', err.response?.data || err.message)
    alert(err.response?.data?.detail || 'Failed to delete project.')
  }
}

const phaseLabel = computed(() =>
  props.phaseName || props.project.phase?.phase_name || props.project.phase_id
)
const licenseLabel = computed(() =>
  props.licenseName || props.project.license?.license_name || props.project.license_id
)
const priorityLabel = computed(() =>
  props.priorityName || props.project.priority?.priority_name || props.project.priority_id
)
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

.image-wrapper {
  width: 100%;
  height: 180px;
  overflow: hidden;
}

.card-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.card:hover .card-image {
  transform: scale(1.05);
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
}

.card-description {
  font-size: 0.95rem;
  color: #555;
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
  color: #333;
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
