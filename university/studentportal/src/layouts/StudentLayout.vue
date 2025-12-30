<template>
  <div class="flex h-screen relative overflow-hidden bg-transparent">
    <!-- Professional Dot Pattern Background -->
    <div class="absolute inset-0 corporate-dot-pattern"></div>
    
    <Sidebar :is-open="sidebarOpen" @close="sidebarOpen = false" @toggle="sidebarOpen = !sidebarOpen" />
    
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
      
      <main class="flex-1 px-4 py-4 overflow-y-auto scrollbar-thin scrollbar-thumb-gray-300 scrollbar-track-transparent">
        <div class="w-full h-full min-h-0">
          <router-view />
        </div>
      </main>
    </div>
    
    <!-- Mobile Overlay -->
    <div
      v-if="sidebarOpen"
      class="fixed inset-0 bg-black/20 backdrop-blur-sm z-40 lg:hidden"
      @click="sidebarOpen = false"
    ></div>
    
  </div>
</template>

<script>
import { ref } from 'vue'
import Sidebar from '@/components/layout/Sidebar.vue'

export default {
  name: 'StudentLayout',
  components: {
    Sidebar
  },
  setup() {
    const sidebarOpen = ref(false)

    return {
      sidebarOpen
    }
  }
}
</script>

<style scoped>
.corporate-dot-pattern {
  background: #ffffff;
  background-image: radial-gradient(circle, #e2e8f0 1px, transparent 1px);
  background-size: 20px 20px;
}
</style>
