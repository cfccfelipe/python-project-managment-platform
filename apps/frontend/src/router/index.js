import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import Dashboard from '../views/Dashboard.vue'
import ProjectForm from '../components/ProjectForm.vue'
import ProjectList from '../views/ProjectList.vue'
import ProjectDetail from '../views/ProjectDetail.vue'
import ProjectEdit from '../views/ProjectEdit.vue'

const routes = [
  { path: '/', name: 'home', component: Home },
  { path: '/login', name: 'login', component: Login },
  { path: '/register', name: 'register', component: Register },

  {
    path: '/dashboard',
    name: 'dashboard',
    component: Dashboard,
    meta: { requiresAuth: true },
  },

  {
    path: '/projects',
    name: 'project-list',
    component: ProjectList,
    meta: { requiresAuth: true },
  },
  {
    path: '/projects/new',
    name: 'project-create',
    component: ProjectForm,
    meta: { requiresAuth: true },
  },
  {
    path: '/project/:id/info',
    name: 'project-detail',
    component: ProjectDetail,
    meta: { requiresAuth: true },
    props: true,
  },
  {
    path: '/project/:id/edit',
    name: 'project-edit',
    component: ProjectEdit,
    meta: { requiresAuth: true },
    props: true,
  },
  {
  path: '/reference/create',
  name: 'reference-create',
  component: () => import('../views/ReferenceCreate.vue'),
  meta: { requiresAuth: true },
 },

]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
