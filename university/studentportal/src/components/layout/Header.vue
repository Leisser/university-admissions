<template>
  <header class="bg-white shadow-sm border-b border-gray-200">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex justify-between items-center h-16">
        <!-- Logo and Title -->
        <div class="flex items-center">
          <button
            @click="$emit('toggle-sidebar')"
            class="p-2 rounded-md text-gray-400 hover:text-gray-500 hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-inset focus:ring-primary-500 lg:hidden"
          >
            <Bars3Icon class="h-6 w-6" />
          </button>
          
          <div class="flex items-center ml-4 lg:ml-0">
            <img 
              src="/logo.png" 
              alt="UTAMU Logo" 
              class="h-8 w-8 object-contain"
            />
            <h1 class="ml-3 text-xl font-semibold text-gray-900">
              Student Portal
            </h1>
          </div>
        </div>

        <!-- Navigation -->
        <nav class="hidden md:flex space-x-8">
          <router-link
            v-for="item in navigation"
            :key="item.name"
            :to="item.href"
            :class="[
              'px-3 py-2 rounded-md text-sm font-medium transition-colors duration-200',
              $route.path === item.href
                ? 'bg-primary-100 text-primary-700'
                : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100'
            ]"
          >
            <component :is="item.icon" class="h-4 w-4 inline mr-2" />
            {{ item.name }}
          </router-link>
        </nav>

        <!-- User Menu -->
        <div class="flex items-center space-x-4">
          <!-- Notifications -->
          <button
            class="p-2 text-gray-400 hover:text-gray-500 focus:outline-none focus:ring-2 focus:ring-primary-500 rounded-md relative"
            @click="showNotifications = !showNotifications"
          >
            <BellIcon class="h-6 w-6" />
            <span v-if="notificationCount > 0" class="absolute -top-1 -right-1 h-4 w-4 bg-error-500 text-white text-xs rounded-full flex items-center justify-center">
              {{ notificationCount }}
            </span>
          </button>

          <!-- Account Switcher -->
          <div v-if="userAccounts.length > 1" class="relative">
            <button
              @click="showAccountSwitcher = !showAccountSwitcher"
              class="flex items-center text-sm text-gray-700 hover:text-gray-900 focus:outline-none focus:ring-2 focus:ring-primary-500 rounded-md p-2"
            >
              <BuildingOfficeIcon class="h-4 w-4 mr-2" />
              {{ activeAccount?.university?.name || 'Select Account' }}
              <ChevronDownIcon class="h-4 w-4 ml-1" />
            </button>

            <!-- Account Switcher Dropdown -->
            <div
              v-if="showAccountSwitcher"
              class="absolute right-0 mt-2 w-64 bg-white rounded-md shadow-lg ring-1 ring-black ring-opacity-5 z-50"
            >
              <div class="py-1">
                <div class="px-4 py-2 text-xs font-semibold text-gray-500 uppercase tracking-wide">
                  Switch Account
                </div>
                <button
                  v-for="account in userAccounts"
                  :key="account.id"
                  :class="[
                    'w-full text-left px-4 py-2 text-sm hover:bg-gray-100 flex items-center',
                    account.id === activeAccount?.id ? 'bg-primary-50 text-primary-700' : 'text-gray-700'
                  ]"
                  @click="switchAccount(account.id)"
                >
                  <BuildingOfficeIcon class="h-4 w-4 mr-3 text-gray-400" />
                  <div>
                    <div class="font-medium">{{ account.university.name }}</div>
                    <div class="text-xs text-gray-500">{{ account.account_type }}</div>
                  </div>
                </button>
              </div>
            </div>
          </div>

          <!-- User Menu -->
          <div class="relative">
            <button
              @click="showUserMenu = !showUserMenu"
              class="flex items-center text-sm text-gray-700 hover:text-gray-900 focus:outline-none focus:ring-2 focus:ring-primary-500 rounded-md p-2"
            >
              <div class="h-8 w-8 bg-primary-100 rounded-full flex items-center justify-center">
                <span class="text-sm font-medium text-primary-700">
                  {{ userInitials }}
                </span>
              </div>
              <span class="ml-2 hidden md:block">{{ userFullName }}</span>
              <ChevronDownIcon class="h-4 w-4 ml-1" />
            </button>

            <!-- User Menu Dropdown -->
            <div
              v-if="showUserMenu"
              class="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg ring-1 ring-black ring-opacity-5 z-50"
            >
              <div class="py-1">
                <router-link
                  to="/profile"
                  class="flex items-center px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                  @click="showUserMenu = false"
                >
                  <UserIcon class="h-4 w-4 mr-3" />
                  Profile
                </router-link>
                <router-link
                  to="/settings"
                  class="flex items-center px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                  @click="showUserMenu = false"
                >
                  <CogIcon class="h-4 w-4 mr-3" />
                  Settings
                </router-link>
                <div class="border-t border-gray-100"></div>
                <button
                  @click="handleLogout"
                  class="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                >
                  <ArrowRightOnRectangleIcon class="h-4 w-4 mr-3" />
                  Sign out
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Mobile Navigation -->
    <div v-if="showMobileMenu" class="md:hidden">
      <div class="px-2 pt-2 pb-3 space-y-1 sm:px-3 bg-gray-50">
        <router-link
          v-for="item in navigation"
          :key="item.name"
          :to="item.href"
          :class="[
            'flex items-center px-3 py-2 rounded-md text-base font-medium',
            $route.path === item.href
              ? 'bg-primary-100 text-primary-700'
              : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
          ]"
          @click="showMobileMenu = false"
        >
          <component :is="item.icon" class="h-5 w-5 mr-3" />
          {{ item.name }}
        </router-link>
      </div>
    </div>
  </header>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useToast } from 'vue-toastification'
import {
  AcademicCapIcon,
  Bars3Icon,
  BellIcon,
  BuildingOfficeIcon,
  ChevronDownIcon,
  UserIcon,
  CogIcon,
  ArrowRightOnRectangleIcon,
  HomeIcon,
  DocumentTextIcon,
  FolderIcon,
  CreditCardIcon,
  UserGroupIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'Header',
  components: {
    AcademicCapIcon,
    Bars3Icon,
    BellIcon,
    BuildingOfficeIcon,
    ChevronDownIcon,
    UserIcon,
    CogIcon,
    ArrowRightOnRectangleIcon
  },
  emits: ['toggle-sidebar'],
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    const toast = useToast()

    // State
    const showUserMenu = ref(false)
    const showAccountSwitcher = ref(false)
    const showMobileMenu = ref(false)
    const showNotifications = ref(false)
    const notificationCount = ref(3)
    const userAccounts = ref([])

    // Navigation items
    const navigation = [
      { name: 'Dashboard', href: '/dashboard', icon: HomeIcon },
      { name: 'Applications', href: '/applications', icon: DocumentTextIcon },
      { name: 'Documents', href: '/documents', icon: FolderIcon },
      { name: 'Payments', href: '/payments', icon: CreditCardIcon },
      { name: 'Profile', href: '/profile', icon: UserGroupIcon }
    ]

    // Computed
    const userFullName = computed(() => authStore.userFullName)
    const activeAccount = computed(() => authStore.activeAccount)
    const userInitials = computed(() => {
      if (!authStore.user) return 'U'
      const { first_name, last_name } = authStore.user
      return `${first_name?.[0] || ''}${last_name?.[0] || ''}`.toUpperCase()
    })

    // Methods
    const fetchUserAccounts = async () => {
      try {
        userAccounts.value = await authStore.getUserAccounts()
      } catch (error) {
        console.error('Failed to fetch user accounts:', error)
      }
    }

    const switchAccount = async (accountId) => {
      try {
        const result = await authStore.switchAccount(accountId)
        if (result.success) {
          toast.success('Account switched successfully')
          showAccountSwitcher.value = false
        }
      } catch (error) {
        toast.error('Failed to switch account')
      }
    }

    const handleLogout = () => {
      authStore.logout()
      toast.success('Logged out successfully')
      router.push('/login')
    }

    const handleClickOutside = (event) => {
      if (!event.target.closest('.relative')) {
        showUserMenu.value = false
        showAccountSwitcher.value = false
        showNotifications.value = false
      }
    }

    onMounted(() => {
      fetchUserAccounts()
      document.addEventListener('click', handleClickOutside)
    })

    onUnmounted(() => {
      document.removeEventListener('click', handleClickOutside)
    })

    return {
      showUserMenu,
      showAccountSwitcher,
      showMobileMenu,
      showNotifications,
      notificationCount,
      userAccounts,
      navigation,
      userFullName,
      activeAccount,
      userInitials,
      switchAccount,
      handleLogout
    }
  }
}
</script>
