<template>
  <div class="home">
    <header class="hero">
      <h1>🚀 Welcome to <span class="highlight">ProjectPulse</span></h1>
      <p class="tagline">Collaborative project and document management, built for scale and auditability.</p>

      <div v-if="auth.token" class="session">
        <p class="status">✅ You are logged in.</p>
        <router-link to="/dashboard" class="btn primary">Go to Dashboard</router-link>
      </div>

      <div v-else class="session">
        <router-link to="/login" class="btn">Login</router-link>
        <router-link to="/register" class="btn">Sign up</router-link>
      </div>
    </header>

    <section class="features">
      <h2>🌟 Key Features</h2>
      <ul>
        <li>🔐 Secure JWT authentication with role-based access</li>
        <li>📁 Project creation, sharing, and audit trails</li>
        <li>📄 Document upload, versioning, and cloud storage</li>
        <li>⚙️ CI/CD pipelines with GitHub Actions and GitLab</li>
        <li>☁️ AWS integration via Terraform (ECS, RDS, S3)</li>
      </ul>
    </section>

    <section class="tech">
      <h2>🧱 Tech Stack</h2>
      <div class="stack-grid">
        <span>Python 3.12</span>
        <span>FastAPI</span>
        <span>PostgreSQL + SQLAlchemy</span>
        <span>AWS S3 + Lambda</span>
        <span>Docker & Compose</span>
        <span>Terraform</span>
        <span>Pydantic v2</span>
        <span>Poetry + Make</span>
      </div>
    </section>

    <section class="roadmap">
      <h2>🛣️ Roadmap Highlights</h2>
      <ul>
        <li>🗄️ Task assignment and calendar</li>
        <li>🔔 Notifications and reminders</li>
        <li>📊 Metrics and dashboards</li>
        <li>👥 Role-based collaboration</li>
      </ul>
    </section>

    <footer class="footer">
      <p>Made with ❤️ by Carlos Felipe Cortés & Ivan Herrera</p>
      <p class="license">MIT Licensed — Q4 2025</p>
    </footer>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useAuthStore } from '../store/auth'

const auth = useAuthStore()

onMounted(() => {
  if (auth.token && !auth.user) {
    auth.fetchUser()
  }
})
</script>

<style scoped>
.home {
  max-width: 960px;
  margin: 0 auto;
  padding: 2rem;
  font-family: 'Segoe UI', sans-serif;
}

.hero {
  text-align: center;
  margin-bottom: 2rem;
}

.highlight {
  color: #007bff;
  font-weight: bold;
}

.tagline {
  font-size: 1.1rem;
  color: #555;
  margin-bottom: 1rem;
}

.session {
  margin-top: 1rem;
  display: flex;
  justify-content: center;
  gap: 1rem;
}

.status {
  font-size: 1rem;
  color: #28a745;
}

.btn {
  padding: 0.6rem 1.2rem;
  font-size: 1rem;
  border: none;
  border-radius: 6px;
  text-decoration: none;
  background-color: #6c757d;
  color: white;
  transition: background-color 0.2s ease;
}

.btn.primary {
  background-color: #007bff;
}

.btn:hover {
  opacity: 0.9;
}

.features,
.tech,
.roadmap {
  margin-top: 2rem;
}

.features ul,
.roadmap ul {
  list-style: none;
  padding-left: 0;
}

.features li,
.roadmap li {
  margin-bottom: 0.5rem;
  font-size: 1rem;
}

.stack-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 0.75rem;
  margin-top: 1rem;
  font-size: 0.95rem;
  color: #333;
}

.footer {
  margin-top: 3rem;
  text-align: center;
  font-size: 0.9rem;
  color: #666;
}

.license {
  margin-top: 0.3rem;
}
</style>
