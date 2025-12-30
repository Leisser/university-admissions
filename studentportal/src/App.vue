<template>
  <div id="app">
    <component :is="currentLayout">
      <router-view />
    </component>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { usePermissionStore } from '@/stores/permissions'
import StudentLayout from '@/layouts/StudentLayout.vue'

const route = useRoute()
const authStore = useAuthStore()
const permissionStore = usePermissionStore()

const currentLayout = computed(() => {
  return route.meta.layout || StudentLayout
})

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
