<template>
  <div>
    <!-- Mobile overlay -->
    <div
      v-if="isOpen"
      class="fixed inset-0 z-40 lg:hidden"
      @click="$emit('close')"
    >
      <div class="absolute inset-0 bg-black bg-opacity-50 backdrop-blur-sm"></div>
    </div>

    <!-- Sidebar -->
    <aside
      :class="[
        'fixed top-0 left-0 z-50 h-full w-72 bg-white/95 backdrop-blur-xl shadow-2xl transform transition-transform duration-300 ease-in-out lg:translate-x-0 border-r border-gray-200/50',
        isOpen ? 'translate-x-0' : '-translate-x-full'
      ]"
    >
      <!-- Header -->
      <div class="p-6 border-b border-gray-200/50 bg-gradient-to-r from-indigo-50 to-purple-50">
        <div class="flex items-center space-x-3">
          <div class="relative">
            <div class="h-10 w-10 bg-gradient-to-br from-indigo-600 to-purple-600 rounded-xl flex items-center justify-center text-white font-bold shadow-lg">
              <svg class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
              </svg>
            </div>
            <div class="absolute -top-1 -right-1 w-3 h-3 bg-green-400 rounded-full border-2 border-white"></div>
          </div>
          <div class="flex-1 min-w-0">
            <h2 class="text-lg font-bold text-gray-800 truncate">Faculty Portal</h2>
            <p class="text-xs text-gray-600 truncate">Teaching & Management</p>
          </div>
        </div>
        <button
          @click="$emit('close')"
          class="lg:hidden absolute top-4 right-4 p-2 hover:bg-white/50 rounded-lg transition-all duration-200"
        >
          <svg class="h-5 w-5 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      <!-- Navigation -->
      <nav class="flex-1 p-4 space-y-6 overflow-y-auto scrollbar-thin scrollbar-thumb-gray-300 scrollbar-track-transparent" style="max-height: calc(100vh - 200px);">
        <!-- Main Navigation -->
        <div class="space-y-1">
          <div class="px-3 py-2">
            <h3 class="text-xs font-semibold text-gray-500 uppercase tracking-wider">Main</h3>
          </div>
          <router-link
            v-for="item in navigation"
            :key="item.name"
            :to="item.path"
            :class="[
              'group flex items-center space-x-3 px-3 py-2.5 rounded-xl transition-all duration-200 relative',
              $route.path === item.path
                ? 'bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-lg shadow-indigo-500/50'
                : 'text-gray-700 hover:bg-gradient-to-r hover:from-indigo-50 hover:to-purple-50 hover:text-indigo-700 hover:shadow-sm'
            ]"
          >
            <div 
              :class="[
                'flex items-center justify-center w-8 h-8 rounded-lg transition-colors duration-200',
                $route.path === item.path
                  ? 'bg-white/20'
                  : 'bg-gray-100 group-hover:bg-indigo-100'
              ]"
            >
              <component 
                :is="item.icon" 
                :class="[
                  'h-4 w-4',
                  $route.path === item.path ? 'text-white' : 'text-gray-600 group-hover:text-indigo-600'
                ]"
              />
            </div>
            <span class="font-medium text-sm">{{ item.name }}</span>
            <div v-if="$route.path === item.path" class="absolute right-2 w-2 h-2 bg-white rounded-full"></div>
          </router-link>
        </div>
      </nav>

      <!-- User Info & Logout -->
      <div class="p-4 border-t border-gray-200/50 bg-gradient-to-r from-gray-50 to-indigo-50/30">
        <div class="space-y-2">
          <!-- User Info Card -->
          <div class="flex items-center space-x-3 p-3 rounded-xl bg-white/60 backdrop-blur-sm border border-gray-200/50 shadow-sm">
            <div class="w-10 h-10 bg-gradient-to-br from-indigo-600 to-purple-600 rounded-full flex items-center justify-center text-white font-semibold shadow-md">
              {{ userInitials }}
            </div>
            <div class="flex-1 min-w-0">
              <p class="text-sm font-semibold text-gray-900 truncate">{{ userName }}</p>
              <p class="text-xs text-gray-500 truncate">{{ userEmail }}</p>
            </div>
          </div>

          <!-- Logout Button -->
          <button
            @click="handleLogout"
            class="w-full flex items-center justify-center space-x-2 px-4 py-2.5 rounded-xl bg-red-50 hover:bg-red-100 text-red-600 font-medium transition-all duration-200 border border-red-200/50"
          >
            <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
            </svg>
            <span>Logout</span>
          </button>
        </div>
      </div>
    </aside>
  </div>
</template>

<script>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
  HomeIcon,
  AcademicCapIcon,
  UserGroupIcon,
  ClipboardDocumentCheckIcon,
  CalendarIcon,
  FolderIcon,
  ExclamationTriangleIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'Sidebar',
  props: {
    isOpen: {
      type: Boolean,
      default: false
    },
    user: {
      type: Object,
      default: null
    }
  },
  emits: ['close', 'toggle'],
  setup(props) {
    const router = useRouter()
    const authStore = useAuthStore()

    const navigation = [
      { name: 'Dashboard', path: '/dashboard', icon: HomeIcon },
      { name: 'Teaching Assignments', path: '/teaching-assignments', icon: AcademicCapIcon },
      { name: 'Course Roster', path: '/course-roster', icon: UserGroupIcon },
      { name: 'Grade Submission', path: '/grade-submission', icon: ClipboardDocumentCheckIcon },
      { name: 'Attendance', path: '/attendance', icon: CalendarIcon },
      { name: 'Course Materials', path: '/course-materials', icon: FolderIcon },
      { name: 'Complaints', path: '/complaints', icon: ExclamationTriangleIcon }
    ]

    const userName = computed(() => {
      if (!props.user) return 'Faculty Member'
      return props.user.faculty_profile?.full_name || props.user.full_name || props.user.email
    })

    const userEmail = computed(() => {
      if (!props.user) return ''
      return props.user.faculty_profile?.email || props.user.email || ''
    })

    const userInitials = computed(() => {
      if (!props.user) return 'FM'
      const name = userName.value
      const parts = name.split(' ')
      if (parts.length >= 2) {
        return (parts[0][0] + parts[1][0]).toUpperCase()
      }
      return name.substring(0, 2).toUpperCase()
    })

    const handleLogout = async () => {
      try {
        await fetch('/api/auth/logout/', {
          method: 'POST',
          credentials: 'include',
        })
      } catch (error) {
        console.error('Logout error:', error)
      }

      authStore.user = null
      authStore.isAuthenticated = false
      localStorage.removeItem('auth_token')
      router.push('/login')
    }

    return {
      navigation,
      userName,
      userEmail,
      userInitials,
      handleLogout
    }
  }
}
</script>

