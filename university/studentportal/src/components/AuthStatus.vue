<template>
  <div class="fixed top-4 right-4 z-50 bg-white/90 backdrop-blur-sm rounded-lg shadow-lg border border-gray-200 p-3 text-xs">
    <div class="flex items-center space-x-2">
      <div :class="[
        'w-2 h-2 rounded-full',
        isAuthenticated ? 'bg-green-500' : 'bg-red-500'
      ]"></div>
      <span class="font-medium">
        {{ isAuthenticated ? 'Authenticated' : 'Not Authenticated' }}
      </span>
    </div>
    <div v-if="isAuthenticated && user" class="mt-1 text-gray-600">
      {{ user.email }}
    </div>
    <div v-if="!isAuthenticated" class="mt-1 text-gray-600">
      <router-link to="/login" class="text-blue-600 hover:underline">
        Go to Login
      </router-link>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'
import { useAuthStore } from '@/stores/auth'

export default {
  name: 'AuthStatus',
  setup() {
    const authStore = useAuthStore()
    
    const isAuthenticated = computed(() => authStore.isAuthenticated)
    const user = computed(() => authStore.user)
    
    return {
      isAuthenticated,
      user
    }
  }
}
</script>
