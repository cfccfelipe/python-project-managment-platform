import { defineStore } from 'pinia'
import api from '../axios'

export const useProjectStore = defineStore('project', {
  state: () => ({
    projects: [],
    current: null,
  }),

  actions: {
    async fetchAll() {
      try {
        const res = await api.get('/projects')
        const list = res.data?.projects
        this.projects = Array.isArray(list)
          ? list.sort((a, b) => a.priority_id - b.priority_id)
          : []
      } catch (err) {
        console.warn('❌ Error al cargar proyectos:', err.response?.data || err.message)
        this.projects = []
      }
    },

    async fetchById(id) {
      try {
        const res = await api.get(`/project/${id}/info`)
        this.current = res.data || null
      } catch (err) {
        console.warn(`❌ Error al cargar proyecto ${id}:`, err.response?.data || err.message)
        this.current = null
      }
    },

    async update(id, payload) {
      try {
        await api.put(`/project/${id}/info`, payload)
      } catch (err) {
        console.warn(`❌ Error al actualizar proyecto ${id}:`, err.response?.data || err.message)
      }
    },

    async delete(id) {
      try {
        await api.delete(`/project/${id}`)
        this.projects = this.projects.filter(p => p.project_id !== id)
        if (this.current?.project_id === id) {
          this.current = null
        }
      } catch (err) {
        console.warn(`❌ Error al eliminar proyecto ${id}:`, err.response?.data || err.message)
      }
    },
  },
})
