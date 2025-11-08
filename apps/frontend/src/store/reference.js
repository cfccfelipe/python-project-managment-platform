import { defineStore } from 'pinia'
import api from '../axios'

export const useReferenceStore = defineStore('reference', {
  state: () => ({
    phases: [],
    licenses: [],
    priorities: [],
    features: [],
    techstack: [],
    tags: [],
    filetypes: [],
    storageoptions: [],
    accessroles: [],
  }),

  actions: {
    async fetchAll() {
      try {
        const [
          phases,
          licenses,
          priorities,
          features,
          techstack,
          tags,
          filetypes,
          storageoptions,
          accessroles,
        ] = await Promise.all([
          api.get('/reference/phases'),
          api.get('/reference/licenses'),
          api.get('/reference/priorities'),
          api.get('/reference/features'),
          api.get('/reference/techstack'),
          api.get('/reference/tags'),
          api.get('/reference/filetypes'),
          api.get('/reference/storageoptions'),
          api.get('/reference/accessroles'),
        ])

        this.phases = Array.isArray(phases.data) ? phases.data : []
        this.licenses = Array.isArray(licenses.data) ? licenses.data : []
        this.priorities = Array.isArray(priorities.data) ? priorities.data : []
        this.features = Array.isArray(features.data) ? features.data : []
        this.techstack = Array.isArray(techstack.data) ? techstack.data : []
        this.tags = Array.isArray(tags.data) ? tags.data : []
        this.filetypes = Array.isArray(filetypes.data) ? filetypes.data : []
        this.storageoptions = Array.isArray(storageoptions.data) ? storageoptions.data : []
        this.accessroles = Array.isArray(accessroles.data) ? accessroles.data : []
      } catch (err) {
        console.warn('❌ Error al cargar referencias:', err.response?.data || err.message)
        // Optional: reset all to empty arrays on failure
        this.phases = []
        this.licenses = []
        this.priorities = []
        this.features = []
        this.techstack = []
        this.tags = []
        this.filetypes = []
        this.storageoptions = []
        this.accessroles = []
      }
    },
  },
})
