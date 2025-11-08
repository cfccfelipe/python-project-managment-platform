<template>
  <div class="dashboard">
    <header class="header">
      <h2>Welcome to your projects</h2>
      <p class="session-status">✅ Session active. You are logged in.</p>
    </header>

    <div class="actions">
      <router-link to="/projects/new" class="btn primary">➕ Create New Project</router-link>
      <router-link to="/projects" class="btn secondary">📂 View All Projects</router-link>
      <router-link to="/reference/create" class="btn secondary">➕ Create Reference</router-link>
    </div>

    <section class="project-list">
      <h3>Your Top 3 Projects <span class="subtitle">(ordered by priority)</span></h3>
      <div class="project-grid">
        <ProjectCard
          v-for="project in topProjects"
          :key="project.project_id"
          :project="project"
          :phaseName="reference.phases.find(p => p.phase_id === project.phase_id)?.phase_name"
          :licenseName="reference.licenses.find(l => l.license_id === project.license_id)?.license_name"
          :priorityName="reference.priorities.find(p => p.priority_id === project.priority_id)?.priority_name"
          @deleted="refresh"
        />
      </div>
    </section>

    <footer class="footer">
      <button class="btn logout" @click="logout">🚪 Logout</button>
    </footer>
  </div>
</template>

<script setup>
import { watch, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'
import { useProjectStore } from '../store/project'
import { useReferenceStore } from '../store/reference'
import ProjectCard from '../components/ProjectCard.vue'

const auth = useAuthStore()
const projectStore = useProjectStore()
const reference = useReferenceStore()
const router = useRouter()

// ✅ Carga segura solo cuando la sesión esté lista
const refresh = () => {
  if (auth.sessionReady) {
    reference.fetchAll()
    projectStore.fetchAll()
  }
}

// ✅ Rehidrata si el token existe pero el usuario no está cargado
onMounted(() => {
  if (auth.token && !auth.user) {
    auth.fetchUser()
  }
})

// ✅ Observa sesión lista para cargar datos protegidos
watch(
  () => auth.sessionReady,
  (ready) => {
    if (ready) {
      refresh()
    }
  },
  { immediate: true }
)

const logout = async () => {
  await auth.logout()
  router.push('/')
}

// ✅ Define orden de prioridad
const priorityWeights = {
  High: 1,
  Medium: 2,
  Low: 3,
  Other: 4,
}

// ✅ Computa top 3 proyectos por prioridad
const topProjects = computed(() => {
  const getPriorityName = id =>
    reference.priorities.find(p => p.priority_id === id)?.priority_name || 'Other'

  return [...projectStore.projects]
    .map(p => ({
      ...p,
      _priorityWeight: priorityWeights[getPriorityName(p.priority_id)] || 4,
    }))
    .sort((a, b) => a._priorityWeight - b._priorityWeight)
    .slice(0, 3)
})
</script>

<style scoped>
.dashboard {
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
  color: #28a745;
}

.actions {
  display: flex;
  justify-content: center;
  gap: 1rem;
  margin-bottom: 2rem;
}

.btn {
  padding: 0.6rem 1.2rem;
  font-size: 1rem;
  border: none;
  border-radius: 6px;
  text-decoration: none;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.primary {
  background-color: #007bff;
  color: white;
}

.secondary {
  background-color: #6c757d;
  color: white;
}

.logout {
  background-color: #dc3545;
  color: white;
}

.btn:hover {
  opacity: 0.9;
}

.project-list {
  margin-top: 2rem;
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

.footer {
  display: flex;
  justify-content: center;
  margin-top: 3rem;
}
</style>
