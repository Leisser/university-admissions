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
    <div :class="sidebarClasses" :style="glassmorphismStyle">
      <!-- Header -->
      <div class="p-6 border-b border-gray-200/50 bg-gradient-to-r from-indigo-50 to-purple-50">
        <div class="flex items-center space-x-3">
          <div class="relative">
            <div class="h-10 w-10 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-lg flex items-center justify-center shadow-sm">
              <AcademicCapIcon class="h-6 w-6 text-white" />
            </div>
            <div class="absolute -top-1 -right-1 w-3 h-3 bg-green-400 rounded-full border-2 border-white"></div>
          </div>
          <div class="flex-1 min-w-0">
            <h2 class="text-lg font-bold text-gray-800 truncate">Student Portal</h2>
            <p v-if="activeAccount" class="text-xs text-gray-600 truncate">
              {{ activeAccount.university.name }}
            </p>
          </div>
        </div>
        <button
          v-if="isMobile"
          @click="$emit('close')"
          class="absolute top-4 right-4 p-2 hover:bg-white/50 rounded-lg transition-all duration-200"
        >
          <svg class="h-5 w-5 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      <!-- Navigation Items -->
      <nav class="flex-1 p-4 space-y-6 overflow-y-auto scrollbar-thin scrollbar-thumb-gray-300 scrollbar-track-transparent">
        <!-- Main Navigation -->
        <div class="space-y-1">
          <div class="px-3 py-2">
            <h3 class="text-xs font-semibold text-gray-500 uppercase tracking-wider">Main</h3>
          </div>
          <router-link
            v-for="item in mainNavigation"
            :key="item.name"
            :to="item.href"
            :class="navLinkClasses(item.href)"
            @click="$emit('close')"
          >
            <div class="flex items-center">
              <div :class="iconContainerClasses(item.href)">
                <component :is="item.icon" class="h-5 w-5" />
              </div>
              <span class="ml-3 font-medium">{{ item.name }}</span>
            </div>
            <Badge
              v-if="item.badge"
              :variant="item.badge.variant"
              size="sm"
              class="ml-auto"
            >
              {{ item.badge.text }}
            </Badge>
          </router-link>
        </div>

        <!-- Student Services -->
        <div class="space-y-1">
          <div class="px-3 py-2">
            <h3 class="text-xs font-semibold text-gray-500 uppercase tracking-wider">Student Services</h3>
          </div>
          <router-link
            v-for="item in studentServices"
            :key="item.name"
            :to="item.href"
            :class="navLinkClasses(item.href)"
            @click="$emit('close')"
          >
            <div class="flex items-center">
              <div :class="iconContainerClasses(item.href)">
                <component :is="item.icon" class="h-5 w-5" />
              </div>
              <span class="ml-3 font-medium">{{ item.name }}</span>
            </div>
            <Badge
              v-if="item.badge"
              :variant="item.badge.variant"
              size="sm"
              class="ml-auto"
            >
              {{ item.badge.text }}
            </Badge>
          </router-link>
        </div>

        <!-- Registration -->
        <div class="space-y-1">
          <div class="px-3 py-2">
            <h3 class="text-xs font-semibold text-gray-500 uppercase tracking-wider">Registration</h3>
          </div>
          <router-link
            v-for="item in registrationNavigation"
            :key="item.name"
            :to="item.href"
            :class="navLinkClasses(item.href)"
            @click="$emit('close')"
          >
            <div class="flex items-center">
              <div :class="iconContainerClasses(item.href)">
                <component :is="item.icon" class="h-5 w-5" />
              </div>
              <span class="ml-3 font-medium">{{ item.name }}</span>
            </div>
            <Badge
              v-if="item.badge"
              :variant="item.badge.variant"
              size="sm"
              class="ml-auto"
            >
              {{ item.badge.text }}
            </Badge>
          </router-link>
        </div>

        <!-- Support -->
        <div class="space-y-1">
          <div class="px-3 py-2">
            <h3 class="text-xs font-semibold text-gray-500 uppercase tracking-wider">Support</h3>
          </div>
          <router-link
            v-for="item in supportNavigation"
            :key="item.name"
            :to="item.href"
            :class="navLinkClasses(item.href)"
            @click="$emit('close')"
          >
            <div class="flex items-center">
              <div :class="iconContainerClasses(item.href)">
                <component :is="item.icon" class="h-5 w-5" />
              </div>
              <span class="ml-3 font-medium">{{ item.name }}</span>
            </div>
            <Badge
              v-if="item.badge"
              :variant="item.badge.variant"
              size="sm"
              class="ml-auto"
            >
              {{ item.badge.text }}
            </Badge>
          </router-link>
        </div>
      </nav>

      <!-- User Info -->
      <div class="p-4 border-t border-gray-200/50 bg-gradient-to-r from-gray-50/50 to-gray-100/30">
        <div class="flex items-center space-x-3 mb-3">
          <div class="relative">
            <div class="h-10 w-10 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-full flex items-center justify-center shadow-sm">
              <span class="text-sm font-bold text-white">{{ userInitials }}</span>
            </div>
            <div class="absolute -bottom-1 -right-1 w-4 h-4 bg-green-400 rounded-full border-2 border-white"></div>
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-sm font-semibold text-gray-900 truncate">{{ userFullName }}</p>
            <p class="text-xs text-gray-600 truncate">{{ activeAccount?.university?.name }}</p>
          </div>
        </div>
        
        <!-- Sign Out Button -->
        <button
          @click="handleSignOut"
          class="w-full flex items-center justify-center px-4 py-2 text-sm font-medium text-red-600 bg-red-50 hover:bg-red-100 border border-red-200 rounded-lg transition-all duration-200 hover:shadow-md"
        >
          <ArrowRightOnRectangleIcon class="h-4 w-4 mr-2" />
          Sign Out
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useToast } from 'vue-toastification'
import { useGlassmorphism } from '@/composables/useGlassmorphism'
import {
  AcademicCapIcon,
  HomeIcon,
  DocumentTextIcon,
  FolderIcon,
  CreditCardIcon,
  UserIcon,
  CogIcon,
  QuestionMarkCircleIcon,
  BellIcon,
  ChartBarIcon,
  ClipboardDocumentListIcon,
  BookOpenIcon,
  CalendarIcon,
  AcademicCapIcon as StudentIcon,
  ArrowRightOnRectangleIcon,
  ShieldCheckIcon,
  ExclamationTriangleIcon,
  ClockIcon,
  QueueListIcon,
  TrophyIcon,
  PresentationChartLineIcon
} from '@heroicons/vue/24/outline'

import Badge from '@/components/ui/Badge.vue'

export default {
  name: 'Sidebar',
  components: {
    AcademicCapIcon,
    ArrowRightOnRectangleIcon,
    Badge
  },
  props: {
    isOpen: {
      type: Boolean,
      default: false
    }
  },
  emits: ['close'],
  setup(props) {
    const route = useRoute()
    const router = useRouter()
    const authStore = useAuthStore()
    const toast = useToast()
    const { getPresetStyle } = useGlassmorphism()

    // Navigation sections
    const mainNavigation = [
      { name: 'Dashboard', href: '/dashboard', icon: HomeIcon },
      { name: 'Applications', href: '/applications', icon: DocumentTextIcon },
      { name: 'Documents', href: '/documents', icon: FolderIcon },
      { name: 'Payments', href: '/payments', icon: CreditCardIcon },
      { name: 'Profile', href: '/profile', icon: UserIcon }
    ]

    const studentServices = [
      { name: 'Academic Records', href: '/academic-records', icon: BookOpenIcon },
      { name: 'Enrollment', href: '/enrollment', icon: StudentIcon },
      { name: 'Course Catalog', href: '/courses', icon: ClipboardDocumentListIcon },
      { name: 'Academic Calendar', href: '/academic-calendar', icon: CalendarIcon },
      { name: 'Grades', href: '/grades', icon: ChartBarIcon },
      { name: 'Schedule', href: '/schedule', icon: CalendarIcon },
      { name: 'Course Enrollment', href: '/course-enrollment', icon: ClipboardDocumentListIcon },
      { name: 'Degree Progress', href: '/degree-progress', icon: PresentationChartLineIcon }
    ]

    const registrationNavigation = [
      { name: 'Academic Standing', href: '/academic-standing', icon: TrophyIcon },
      { name: 'Registration Holds', href: '/registration-holds', icon: ExclamationTriangleIcon },
      { name: 'Waitlists', href: '/waitlists', icon: QueueListIcon },
      { name: 'Registration Appointment', href: '/registration-appointment', icon: ClockIcon }
    ]

    const supportNavigation = [
      { name: 'Notifications', href: '/notifications', icon: BellIcon },
      { name: 'Help Center', href: '/help', icon: QuestionMarkCircleIcon },
      { name: 'Settings', href: '/settings', icon: CogIcon }
    ]

    // Computed
    const userFullName = computed(() => authStore.userFullName)
    const activeAccount = computed(() => authStore.activeAccount)
    const userInitials = computed(() => {
      if (!authStore.user) return 'U'
      const { first_name, last_name } = authStore.user
      return `${first_name?.[0] || ''}${last_name?.[0] || ''}`.toUpperCase()
    })

    const isMobile = computed(() => {
      if (typeof window !== 'undefined') {
        return window.innerWidth < 1024
      }
      return false
    })

    const sidebarClasses = computed(() => {
      return [
        'fixed inset-y-0 left-0 z-50 w-72 transform transition-transform duration-300 ease-in-out lg:translate-x-0 flex flex-col',
        props.isOpen ? 'translate-x-0' : '-translate-x-full'
      ].join(' ')
    })

    const glassmorphismStyle = getPresetStyle('sidebar')

    const navLinkClasses = (href) => {
      const isActive = route.path === href
      return [
        'group flex items-center justify-between px-4 py-3 text-sm font-medium rounded-xl transition-all duration-200 hover:scale-105',
        isActive
          ? 'bg-gradient-to-r from-indigo-500 to-purple-600 text-white shadow-lg'
          : 'text-gray-700 hover:bg-white/50 hover:shadow-md'
      ].join(' ')
    }

    const iconContainerClasses = (href) => {
      const isActive = route.path === href
      return [
        'flex items-center justify-center w-8 h-8 rounded-lg transition-all duration-200',
        isActive
          ? 'bg-white/20 text-white'
          : 'bg-gradient-to-br from-indigo-100 to-purple-100 text-indigo-600 group-hover:from-indigo-200 group-hover:to-purple-200'
      ].join(' ')
    }

    const handleSignOut = async () => {
      try {
        await authStore.logout()
        toast.success('Signed out successfully')
        router.push('/login')
      } catch (error) {
        console.error('Sign out error:', error)
        toast.error('Failed to sign out')
      }
    }

    return {
      mainNavigation,
      studentServices,
      registrationNavigation,
      supportNavigation,
      userFullName,
      activeAccount,
      userInitials,
      isMobile,
      sidebarClasses,
      glassmorphismStyle,
      navLinkClasses,
      iconContainerClasses,
      handleSignOut
    }
  }
}
</script>
