import { defineStore } from 'pinia'
import api from '../axios'

export const useProjectStore = defineStore('project', {
  state: () => ({
    projects: [],
    current: null,
  }),

  actions: {
    async fetchAll() {
      const res = await api.get('/projects')
      this.projects = res.data.projects.sort((a, b) => a.priority_id - b.priority_id)
    },

    async fetchById(id) {
      const res = await api.get(`/project/${id}/info`)
      this.current = res.data
    },

    async update(id, payload) {
      await api.put(`/project/${id}/info`, payload)
    },

    async delete(id) {
      await api.delete(`/project/${id}`)
      this.projects = this.projects.filter(p => p.project_id !== id)
    },
  },
})

