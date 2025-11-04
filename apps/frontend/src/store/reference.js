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

      this.phases = phases.data
      this.licenses = licenses.data
      this.priorities = priorities.data
      this.features = features.data
      this.techstack = techstack.data
      this.tags = tags.data
      this.filetypes = filetypes.data
      this.storageoptions = storageoptions.data
      this.accessroles = accessroles.data
    },
  },
})
