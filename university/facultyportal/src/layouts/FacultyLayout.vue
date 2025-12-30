<template>
  <div class="flex h-screen relative overflow-hidden bg-gradient-to-br from-gray-50 via-indigo-50/30 to-purple-50/20">
    <!-- Enhanced Dot Pattern Background -->
    <div class="absolute inset-0 enhanced-dot-pattern"></div>

    <Sidebar
      :is-open="sidebarOpen"
      :user="user"
      @close="sidebarOpen = false"
      @toggle="sidebarOpen = !sidebarOpen"
    />

    <div class="flex-1 flex flex-col min-w-0 relative z-10 lg:ml-72">
      <!-- Mobile Menu Button -->
      <button
        @click="sidebarOpen = !sidebarOpen"
        class="fixed top-4 left-4 z-50 lg:hidden p-2 bg-white/90 backdrop-blur-sm rounded-lg shadow-lg border border-white/60 hover:bg-white transition-all duration-200"
      >
        <svg class="h-6 w-6 text-gray-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
        </svg>
      </button>

      <main
        class="flex-1 px-4 py-4 overflow-y-auto scrollbar-thin scrollbar-thumb-indigo-300/50 scrollbar-track-transparent"
      >
        <div class="w-full h-full min-h-0">
          <router-view />
        </div>
      </main>
    </div>

    <!-- Enhanced Mobile Overlay -->
    <div
      v-if="sidebarOpen"
      class="fixed inset-0 bg-indigo-900/20 backdrop-blur-sm z-40 lg:hidden"
      @click="sidebarOpen = false"
    ></div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import Sidebar from '@/components/layout/Sidebar.vue'

export default {
  name: 'FacultyLayout',
  components: {
    Sidebar
  },
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    const sidebarOpen = ref(false)
    const user = ref(null)

    onMounted(async () => {
      // Verify the session with the server
      const result = await authStore.getCurrentUser()

      if (result.success) {
        // authStore.user already contains the full data
        user.value = authStore.user
      } else {
        // If session verification fails, redirect to login
        router.push('/login')
      }
    })

    return {
      sidebarOpen,
      user
    }
  }
}
</script>

<style scoped>
.enhanced-dot-pattern {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  background-image: 
    radial-gradient(circle at 25% 25%, rgba(79, 70, 229, 0.1) 1px, transparent 1px),
    radial-gradient(circle at 75% 75%, rgba(147, 51, 234, 0.1) 1px, transparent 1px);
  background-size: 30px 30px, 20px 20px;
  background-position: 0 0, 15px 15px;
}
</style>

