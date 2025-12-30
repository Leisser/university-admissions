<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { usePermissionStore } from '@/stores/permissions'

const authStore = useAuthStore()
const permissionStore = usePermissionStore()

onMounted(async () => {
  // Initialize authentication and permissions
  try {
    await authStore.initializeAuth()
    if (authStore.isAuthenticated) {
      await permissionStore.loadUserPermissions()
    }
  } catch (error) {
    console.log('Auth initialization failed, continuing without auth:', error)
    // Continue without authentication for development
  }
})
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  background-color: #f5f5f5;
}
</style>
