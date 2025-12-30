<template>
  <header class="flex-shrink-0 sticky top-0 z-30" :style="enhancedGlassmorphismStyle">
    <div class="flex items-center justify-between h-20 mx-8 py-4">
      <div class="flex items-center space-x-4">
        <button
          @click="$emit('menu-click')"
          class="lg:hidden p-2.5 hover:bg-wine-100/80 rounded-xl transition-all duration-200 hover:shadow-sm"
        >
          <svg class="h-5 w-5 text-gray-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M4 6h16M4 12h16M4 18h16"
            />
          </svg>
        </button>
        <div class="flex items-center space-x-3">
          <div
            class="w-10 h-10 bg-gradient-to-br from-wine-600 to-purple-600 rounded-xl flex items-center justify-center shadow-sm"
          >
            <svg class="h-5 w-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
              />
            </svg>
          </div>
          <div>
            <h1 class="text-lg font-bold text-gray-900 tracking-tight">
              {{ pageTitle }}
            </h1>
            <p v-if="activeAccount" class="text-xs text-gray-600 font-medium">
              {{ activeAccount.university.name }}
            </p>
          </div>
        </div>
      </div>

      <div class="flex items-center space-x-3">
        <!-- Search -->
        <div class="hidden md:block relative">
          <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <svg
              class="h-4 w-4 text-gray-400"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
              />
            </svg>
          </div>
          <input
            type="text"
            placeholder="Search..."
            class="w-64 pl-10 pr-4 py-3 text-sm bg-gray-50/80 border border-gray-200/50 rounded-xl focus:outline-none focus:ring-2 focus:ring-wine-500/20 focus:border-wine-500 transition-all duration-200"
          />
        </div>

        <!-- Notifications -->
        <button
          class="relative p-3 text-gray-500 hover:text-gray-700 hover:bg-wine-100/80 rounded-xl transition-all duration-200 hover:shadow-sm group"
        >
          <svg
            class="h-5 w-5 group-hover:scale-110 transition-transform duration-200"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M15 17h5l-5 5v-5zM9 7H4l5-5v5z"
            />
          </svg>
          <span
            class="absolute top-2 right-2 block h-2 w-2 rounded-full bg-red-500 ring-2 ring-white"
          ></span>
        </button>

        <!-- Quick Actions -->
        <div class="hidden lg:flex items-center space-x-2">
          <button
            class="p-3 text-gray-500 hover:text-gray-700 hover:bg-wine-100/80 rounded-xl transition-all duration-200 hover:shadow-sm"
          >
            <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M12 6v6m0 0v6m0-6h6m-6 0H6"
              />
            </svg>
          </button>
          <button
            class="p-3 text-gray-500 hover:text-gray-700 hover:bg-wine-100/80 rounded-xl transition-all duration-200 hover:shadow-sm"
          >
            <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"
              />
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"
              />
            </svg>
          </button>
        </div>

        <!-- User Menu -->
        <div class="relative">
          <button
            @click="toggleUserMenu"
            class="flex items-center space-x-3 p-3 hover:bg-wine-100/80 rounded-xl transition-all duration-200 hover:shadow-sm group"
          >
            <div class="relative">
              <div
                class="w-9 h-9 bg-gradient-to-br from-wine-600 to-purple-600 rounded-xl flex items-center justify-center shadow-sm group-hover:shadow-md transition-shadow duration-200"
              >
                <span class="text-white text-sm font-bold">
                  {{ userInitials }}
                </span>
              </div>
              <div
                class="absolute -bottom-1 -right-1 w-3 h-3 bg-green-400 rounded-full border-2 border-white"
              ></div>
            </div>
            <div class="hidden md:block text-left">
              <p class="text-xs font-semibold text-gray-900">
                {{ userName }}
              </p>
              <p class="text-xs text-gray-600">
                {{ userEmail }}
              </p>
            </div>
            <svg
              class="h-4 w-4 text-gray-400 group-hover:text-gray-600 transition-colors duration-200"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M19 9l-7 7-7-7"
              />
            </svg>
          </button>

          <!-- User Dropdown Menu -->
          <div
            v-if="showUserMenu"
            class="absolute right-0 mt-2 w-56 bg-white/90 backdrop-blur-md rounded-xl shadow-lg border border-white/60 py-2 z-50"
          >
            <div class="px-4 py-3 border-b border-gray-200/50">
              <p class="text-sm font-semibold text-gray-900">{{ userName }}</p>
              <p class="text-xs text-gray-600">{{ userEmail }}</p>
            </div>

            <div class="py-2">
              <button
                @click="goToProfile"
                class="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-50/80 transition-colors duration-200"
              >
                <svg
                  class="h-4 w-4 mr-3 text-gray-400"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"
                  />
                </svg>
                Profile
              </button>

              <button
                @click="goToSettings"
                class="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-50/80 transition-colors duration-200"
              >
                <svg
                  class="h-4 w-4 mr-3 text-gray-400"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"
                  />
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"
                  />
                </svg>
                Settings
              </button>
            </div>

            <div class="border-t border-gray-200/50 py-2">
              <button
                @click="signOut"
                class="flex items-center w-full px-4 py-2 text-sm text-red-600 hover:bg-red-50/80 transition-colors duration-200"
              >
                <svg
                  class="h-4 w-4 mr-3 text-red-500"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"
                  />
                </svg>
                Sign Out
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </header>
</template>

<script>
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

export default {
  name: 'TopNav',
  props: {
    user: {
      type: Object,
      default: null
    },
    activeAccount: {
      type: Object,
      default: null
    }
  },
  emits: ['menu-click'],
  setup(props) {
    const route = useRoute()
    const router = useRouter()
    const authStore = useAuthStore()
    const showUserMenu = ref(false)

    const pageTitle = computed(() => {
      const routeName = route.name
      const titles = {
        Dashboard: 'Dashboard',
        Universities: 'University Management',
        Seasons: 'Season Management',
        Intakes: 'Intake Management',
        Programs: 'Program Management',
        Students: 'Student Management',
        Users: 'User Management',
        Roles: 'Role Management',
        Permissions: 'Permission Management',
        Applications: 'Application Management',
        AutoProcessing: 'Auto Processing',
        Finance: 'Finance Management',
        AccountManagement: 'Account Management',
        Settings: 'Settings'
      }
      return titles[routeName] || 'Dashboard'
    })

    const userInitials = computed(() => {
      if (!props.user) return 'U'
      const first = props.user.first_name?.[0] || ''
      const last = props.user.last_name?.[0] || ''
      return (first + last).toUpperCase()
    })

    const userName = computed(() => {
      if (!props.user) return 'User'
      return (
        props.user.full_name ||
        `${props.user.first_name || ''} ${props.user.last_name || ''}`.trim() ||
        'User'
      )
    })

    const userEmail = computed(() => {
      return props.user?.email || 'user@example.com'
    })

    const enhancedGlassmorphismStyle = {
      borderRadius: '0 0 16px 16px',
      border: '2px solid rgba(139, 69, 19, 0.2)',
      borderTop: 'none',
      background:
        'linear-gradient(97deg, rgba(139, 69, 19, 0.1) 0%, rgba(147, 51, 234, 0.05) 95.92%)',
      boxShadow: '0 8px 32px 0 rgba(139, 69, 19, 0.15)',
      backdropFilter: 'blur(8px)'
    }

    // Methods
    const toggleUserMenu = () => {
      showUserMenu.value = !showUserMenu.value
    }

    const closeUserMenu = () => {
      showUserMenu.value = false
    }

    const goToProfile = () => {
      closeUserMenu()
      router.push('/profile')
    }

    const goToSettings = () => {
      closeUserMenu()
      router.push('/settings')
    }

    const signOut = async () => {
      closeUserMenu()
      try {
        await authStore.logout()
        router.push('/login')
      } catch (error) {
        console.error('Logout failed:', error)
        // Still redirect to login even if logout fails
        router.push('/login')
      }
    }

    // Close menu when clicking outside
    const handleClickOutside = event => {
      if (showUserMenu.value && !event.target.closest('.relative')) {
        closeUserMenu()
      }
    }

    onMounted(() => {
      document.addEventListener('click', handleClickOutside)
    })

    onUnmounted(() => {
      document.removeEventListener('click', handleClickOutside)
    })

    return {
      pageTitle,
      userInitials,
      userName,
      userEmail,
      enhancedGlassmorphismStyle,
      showUserMenu,
      toggleUserMenu,
      goToProfile,
      goToSettings,
      signOut
    }
  }
}
</script>
