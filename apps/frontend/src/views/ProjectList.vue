<template>
  <div class="project-list">
    <header class="header">
      <h2>All Projects</h2>
      <p class="session-status">📂 Viewing all projects</p>
    </header>

    <section class="filters">
      <div class="filter-group">
        <div class="filter">
          <label>Phase</label>
          <select v-model.number="filters.phase">
            <option value="">All</option>
            <option
              v-for="p in reference.phases"
              :key="p.phase_id"
              :value="p.phase_id"
            >
              {{ p.phase_name }}
            </option>
          </select>
        </div>

        <div class="filter">
          <label>License</label>
          <select v-model.number="filters.license">
            <option value="">All</option>
            <option
              v-for="l in reference.licenses"
              :key="l.license_id"
              :value="l.license_id"
            >
              {{ l.license_name }}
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
      </div>
    </section>

    <section class="project-list">
      <h3>Projects <span class="subtitle">(filtered by criteria)</span></h3>
      <div class="project-grid">
        <ProjectCard
          v-for="project in filteredProjects"
          :key="project.project_id"
          :project="project"
          :phaseName="reference.phases.find(p => p.phase_id === project.phase_id)?.phase_name"
          :licenseName="reference.licenses.find(l => l.license_id === project.license_id)?.license_name"
          :priorityName="reference.priorities.find(p => p.priority_id === project.priority_id)?.priority_name"
          @deleted="refresh"
        />
      </div>
    </section>
  </div>
</template>

<script setup>
import { reactive, computed, onMounted, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { useAuthStore } from '../store/auth'
import { useProjectStore } from '../store/project'
import { useReferenceStore } from '../store/reference'
import ProjectCard from '../components/ProjectCard.vue'

const auth = useAuthStore()
const projectStore = useProjectStore()
const reference = useReferenceStore()

const { token, user, sessionReady } = storeToRefs(auth)

const filters = reactive({
  phase: '',
  license: '',
  priority: '',
})

// ✅ Rehidrata si el token existe pero el usuario no está cargado
onMounted(() => {
  if (token.value && !user.value) {
    auth.fetchUser()
  }
})

// ✅ Carga segura solo cuando la sesión esté lista y el token está disponible
const refresh = () => {
  const rawToken = localStorage.getItem('token') || token.value
  if (sessionReady.value && rawToken) {
    console.log('🔐 Token activo en refresh:', rawToken)
    reference.fetchAll()
    projectStore.fetchAll()
  } else {
    console.warn('⚠️ refresh bloqueado — sesiónReady:', sessionReady.value, 'token:', rawToken)
  }
}

// ✅ Observa sesión lista para cargar datos protegidos
watch(sessionReady, (ready) => {
  if (ready && token.value) {
    refresh()
  }
}, { immediate: true })

// ✅ Computa proyectos filtrados
const filteredProjects = computed(() => {
  return projectStore.projects.filter(p => {
    const matchPhase = !filters.phase || p.phase_id === filters.phase
    const matchLicense = !filters.license || p.license_id === filters.license
    const matchPriority = !filters.priority || p.priority_id === filters.priority
    return matchPhase && matchLicense && matchPriority
  })
})

// ✅ Exponer refresh si se usa en el template
defineExpose({ refresh })
</script>

<style scoped>
.project-list {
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

.project-list h3 {
  font-size: 1.4rem;
  margin-bottom: 1rem;
  text-align: center;
}

.subtitle {
  font-size: 0.9rem;
  color: #666;
  margin-left: 0.5rem;
}

.project-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 1.5rem;
}
</style>
