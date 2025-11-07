<template>
  <Layout />
</template>

<script setup>
import { onMounted, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { useAuthStore } from './store/auth'
import Layout from './components/Layout.vue'

const auth = useAuthStore()
const { token, user } = storeToRefs(auth)

// ✅ Rehidrata sesión si el token aparece después (por login o restauración)
watch(
  token,
  (value) => {
    if (value && !user.value) {
      auth.fetchUser()
    }
  },
  { immediate: true }
)

// ✅ Trazabilidad en consola para debugging
onMounted(() => {
  console.log('🔐 App mounted — token:', token.value)
})
</script>
