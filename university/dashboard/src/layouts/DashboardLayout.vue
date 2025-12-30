<template>
  <div class="flex h-screen relative overflow-hidden bg-gradient-to-br from-gray-50 via-wine-50/30 to-purple-50/20">
    <!-- Enhanced Dot Pattern Background -->
    <div class="absolute inset-0 enhanced-dot-pattern"></div>

    <Sidebar
      :is-open="sidebarOpen"
      :active-account="activeAccount"
      :user="user"
      @close="sidebarOpen = false"
    />

    <div class="flex-1 flex flex-col min-w-0 relative z-10">
      <TopNav :user="user" :active-account="activeAccount" @menu-click="sidebarOpen = true" />

      <main
        class="flex-1 px-6 py-6 overflow-y-auto scrollbar-thin scrollbar-thumb-wine-300/50 scrollbar-track-transparent"
      >
        <div class="w-full">
          <router-view />
        </div>
      </main>
    </div>

    <!-- Enhanced Mobile Overlay -->
    <div
      v-if="sidebarOpen"
      class="fixed inset-0 bg-wine-900/20 backdrop-blur-sm z-40 lg:hidden"
      @click="sidebarOpen = false"
    ></div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import Sidebar from '@/components/layout/Sidebar.vue'
import TopNav from '@/components/layout/TopNav.vue'

export default {
  name: 'DashboardLayout',
  components: {
    Sidebar,
    TopNav
  },
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    const sidebarOpen = ref(false)
    const user = ref(null)
    const activeAccount = ref(null)

    onMounted(async () => {
      // Initialize auth from localStorage first
      authStore.initializeAuth()

      // Set initial values from store
      user.value = authStore.user
      activeAccount.value = authStore.activeAccount

      // If we have a token, verify the session with the server
      if (authStore.isAuthenticated) {
        const result = await authStore.getCurrentUser()
        if (result.success) {
          user.value = result.data.user
          activeAccount.value = result.data.active_account
        } else {
          // If session verification fails, redirect to login
          router.push('/login')
        }
      } else {
        // If not authenticated, redirect to login
        router.push('/login')
      }
    })

    return {
      sidebarOpen,
      user,
      activeAccount
    }
  }
}
</script>

<style scoped>
.enhanced-dot-pattern {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  background-image: 
    radial-gradient(circle at 25% 25%, rgba(139, 69, 19, 0.1) 1px, transparent 1px),
    radial-gradient(circle at 75% 75%, rgba(147, 51, 234, 0.1) 1px, transparent 1px);
  background-size: 30px 30px, 20px 20px;
  background-position: 0 0, 15px 15px;
}
</style>
