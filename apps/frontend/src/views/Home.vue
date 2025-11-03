<template>
  <div>
    <h1>Welcome to ProjectPulse</h1>

    <div v-if="auth.token">
      <p>You logged in.</p>
      <router-link to="/dashboard">Go to Dashboard</router-link>
    </div>

    <div v-else>
      <router-link to="/login">Login</router-link> |
      <router-link to="/register">Sign up</router-link>
    </div>
  </div>
</template>

<script setup>
import { useAuthStore } from '../store/auth'

const auth = useAuthStore()
</script>
