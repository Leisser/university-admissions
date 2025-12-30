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
            <img 
              src="/logo.png" 
              alt="UTAMU Logo" 
              class="h-10 w-10 object-contain rounded-lg shadow-sm"
            />
            <div class="absolute -top-1 -right-1 w-3 h-3 bg-green-400 rounded-full border-2 border-white"></div>
          </div>
          <div class="flex-1 min-w-0">
            <h2 class="text-lg font-bold text-gray-800 truncate">UTAMU Admin</h2>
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
            class="group flex items-center space-x-3 px-3 py-2.5 rounded-xl text-gray-700 hover:bg-gradient-to-r hover:from-indigo-50 hover:to-purple-50 hover:text-indigo-700 hover:shadow-sm transition-all duration-200 relative"
          >
            <div class="flex items-center justify-center w-8 h-8 rounded-lg bg-gray-100 group-hover:bg-indigo-100 transition-colors duration-200" :class="{ 'bg-white/20': $route.path === item.href }">
              <component :is="item.iconComponent" class="h-4 w-4" :class="{ 'text-white': $route.path === item.href }" />
            </div>
            <span class="font-medium text-sm">{{ item.name }}</span>
            <div v-if="$route.path === item.href" class="absolute right-2 w-2 h-2 bg-white rounded-full"></div>
          </router-link>
        </div>

        <!-- Academic Management Section -->
        <div class="space-y-1">
          <button
            @click="toggleAcademicSettings"
            class="w-full flex items-center justify-between px-3 py-2.5 text-xs font-semibold text-gray-500 uppercase tracking-wider hover:bg-gray-50/50 rounded-xl transition-all duration-200 group"
          >
            <div class="flex items-center space-x-2">
              <div class="flex items-center justify-center w-6 h-6 rounded-md bg-purple-100 group-hover:bg-purple-200 transition-colors duration-200">
                <AcademicCapIcon class="h-3.5 w-3.5 text-purple-600" />
              </div>
              <span>Academic Management</span>
            </div>
            <component
              :is="academicSettingsExpanded ? 'ChevronDownIcon' : 'ChevronRightIcon'"
              class="h-4 w-4 text-gray-400 transition-transform duration-200"
              :class="{ 'rotate-90': academicSettingsExpanded }"
            />
          </button>
          <div v-show="academicSettingsExpanded" class="space-y-1 ml-4 border-l-2 border-gray-100 pl-4">
            <router-link
              v-for="item in academicNavigation"
              :key="item.name"
              :to="item.href"
              :class="navLinkClasses(item.href)"
              class="group flex items-center space-x-3 px-3 py-2 rounded-lg text-gray-600 hover:bg-gradient-to-r hover:from-purple-50 hover:to-indigo-50 hover:text-purple-700 hover:shadow-sm transition-all duration-200 relative"
            >
              <div class="flex items-center justify-center w-6 h-6 rounded-md bg-gray-100 group-hover:bg-purple-100 transition-colors duration-200" :class="{ 'bg-white/20': $route.path === item.href }">
                <component :is="item.iconComponent" class="h-3.5 w-3.5" :class="{ 'text-white': $route.path === item.href }" />
              </div>
              <span class="font-medium text-sm">{{ item.name }}</span>
              <div v-if="$route.path === item.href" class="absolute right-2 w-1.5 h-1.5 bg-white rounded-full"></div>
            </router-link>
          </div>
        </div>

        <!-- Programs Section -->
        <div class="space-y-1">
          <button
            @click="toggleProgramsSettings"
            class="w-full flex items-center justify-between px-3 py-2.5 text-xs font-semibold text-gray-500 uppercase tracking-wider hover:bg-gray-50/50 rounded-xl transition-all duration-200 group"
          >
            <div class="flex items-center space-x-2">
              <div class="flex items-center justify-center w-6 h-6 rounded-md bg-blue-100 group-hover:bg-blue-200 transition-colors duration-200">
                <BookOpenIcon class="h-3.5 w-3.5 text-blue-600" />
              </div>
              <span>Programs</span>
            </div>
            <component
              :is="programsSettingsExpanded ? 'ChevronDownIcon' : 'ChevronRightIcon'"
              class="h-4 w-4 text-gray-400 transition-transform duration-200"
              :class="{ 'rotate-90': programsSettingsExpanded }"
            />
          </button>
          <div v-show="programsSettingsExpanded" class="space-y-1 ml-4 border-l-2 border-gray-100 pl-4">
            <router-link
              v-for="item in programsNavigation"
              :key="item.name"
              :to="item.href"
              :class="navLinkClasses(item.href)"
              @click="console.log('Sidebar: Clicking on', item.name, 'href:', item.href)"
              class="group flex items-center space-x-3 px-3 py-2 rounded-lg text-gray-600 hover:bg-gradient-to-r hover:from-blue-50 hover:to-indigo-50 hover:text-blue-700 hover:shadow-sm transition-all duration-200 relative"
            >
              <div class="flex items-center justify-center w-6 h-6 rounded-md bg-gray-100 group-hover:bg-blue-100 transition-colors duration-200" :class="{ 'bg-white/20': $route.path === item.href }">
                <component :is="item.iconComponent" class="h-3.5 w-3.5" :class="{ 'text-white': $route.path === item.href }" />
              </div>
              <span class="font-medium text-sm">{{ item.name }}</span>
              <div v-if="$route.path === item.href" class="absolute right-2 w-1.5 h-1.5 bg-white rounded-full"></div>
            </router-link>
          </div>
        </div>

        <!-- Applications & Admissions Section -->
        <div class="space-y-1">
          <button
            @click="toggleApplicationsSettings"
            class="w-full flex items-center justify-between px-3 py-2.5 text-xs font-semibold text-gray-500 uppercase tracking-wider hover:bg-gray-50/50 rounded-xl transition-all duration-200 group"
          >
            <div class="flex items-center space-x-2">
              <div class="flex items-center justify-center w-6 h-6 rounded-md bg-green-100 group-hover:bg-green-200 transition-colors duration-200">
                <DocumentTextIcon class="h-3.5 w-3.5 text-green-600" />
              </div>
              <span>Applications</span>
            </div>
            <component 
              :is="applicationsSettingsExpanded ? 'ChevronDownIcon' : 'ChevronRightIcon'" 
              class="h-4 w-4 text-gray-400 transition-transform duration-200"
              :class="{ 'rotate-90': applicationsSettingsExpanded }"
            />
          </button>
          <div v-show="applicationsSettingsExpanded" class="space-y-1 ml-4 border-l-2 border-gray-100 pl-4">
            <router-link
              v-for="item in applicationsNavigation"
              :key="item.name"
              :to="item.href"
              :class="navLinkClasses(item.href)"
              class="group flex items-center space-x-3 px-3 py-2 rounded-lg text-gray-600 hover:bg-gradient-to-r hover:from-green-50 hover:to-emerald-50 hover:text-green-700 hover:shadow-sm transition-all duration-200 relative"
            >
              <div class="flex items-center justify-center w-6 h-6 rounded-md bg-gray-100 group-hover:bg-green-100 transition-colors duration-200" :class="{ 'bg-white/20': $route.path === item.href }">
                <component :is="item.iconComponent" class="h-3.5 w-3.5" :class="{ 'text-white': $route.path === item.href }" />
              </div>
              <span class="font-medium text-sm">{{ item.name }}</span>
              <div v-if="$route.path === item.href" class="absolute right-2 w-1.5 h-1.5 bg-white rounded-full"></div>
            </router-link>
          </div>
        </div>

        <!-- Branch Settings Section -->
        <div class="space-y-1">
          <button
            @click="toggleBranchSettings"
            class="w-full flex items-center justify-between px-3 py-2.5 text-xs font-semibold text-gray-500 uppercase tracking-wider hover:bg-gray-50/50 rounded-xl transition-all duration-200 group"
          >
            <div class="flex items-center space-x-2">
              <div class="flex items-center justify-center w-6 h-6 rounded-md bg-purple-100 group-hover:bg-purple-200 transition-colors duration-200">
                <BuildingLibraryIcon class="h-3.5 w-3.5 text-purple-600" />
              </div>
              <span>Branch Settings</span>
            </div>
            <component 
              :is="branchSettingsExpanded ? 'ChevronDownIcon' : 'ChevronRightIcon'" 
              class="h-4 w-4 text-gray-400 transition-transform duration-200"
              :class="{ 'rotate-90': branchSettingsExpanded }"
            />
          </button>
          <div v-show="branchSettingsExpanded" class="space-y-1 ml-4 border-l-2 border-gray-100 pl-4">
            <router-link
              v-for="item in branchSettingsNavigation"
              :key="item.name"
              :to="item.href"
              :class="navLinkClasses(item.href)"
              class="group flex items-center space-x-3 px-3 py-2 rounded-lg text-gray-600 hover:bg-gradient-to-r hover:from-purple-50 hover:to-violet-50 hover:text-purple-700 hover:shadow-sm transition-all duration-200 relative"
            >
              <div class="flex items-center justify-center w-6 h-6 rounded-md bg-gray-100 group-hover:bg-purple-100 transition-colors duration-200" :class="{ 'bg-white/20': $route.path === item.href }">
                <component :is="item.iconComponent" class="h-3.5 w-3.5" :class="{ 'text-white': $route.path === item.href }" />
              </div>
              <span class="font-medium text-sm">{{ item.name }}</span>
              <div v-if="$route.path === item.href" class="absolute right-2 w-1.5 h-1.5 bg-white rounded-full"></div>
            </router-link>
          </div>
        </div>

        <!-- User Settings Section -->
        <div class="space-y-1">
          <button
            @click="toggleUserSettings"
            class="w-full flex items-center justify-between px-3 py-2.5 text-xs font-semibold text-gray-500 uppercase tracking-wider hover:bg-gray-50/50 rounded-xl transition-all duration-200 group"
          >
            <div class="flex items-center space-x-2">
              <div class="flex items-center justify-center w-6 h-6 rounded-md bg-orange-100 group-hover:bg-orange-200 transition-colors duration-200">
                <UserCircleIcon class="h-3.5 w-3.5 text-orange-600" />
              </div>
              <span>User Settings</span>
            </div>
            <component 
              :is="userSettingsExpanded ? 'ChevronDownIcon' : 'ChevronRightIcon'" 
              class="h-4 w-4 text-gray-400 transition-transform duration-200"
              :class="{ 'rotate-90': userSettingsExpanded }"
            />
          </button>
          <div v-show="userSettingsExpanded" class="space-y-1 ml-4 border-l-2 border-gray-100 pl-4">
            <router-link
              v-for="item in userSettingsNavigation"
              :key="item.name"
              :to="item.href"
              :class="navLinkClasses(item.href)"
              class="group flex items-center space-x-3 px-3 py-2 rounded-lg text-gray-600 hover:bg-gradient-to-r hover:from-orange-50 hover:to-amber-50 hover:text-orange-700 hover:shadow-sm transition-all duration-200 relative"
            >
              <div class="flex items-center justify-center w-6 h-6 rounded-md bg-gray-100 group-hover:bg-orange-100 transition-colors duration-200" :class="{ 'bg-white/20': $route.path === item.href }">
                <component :is="item.iconComponent" class="h-3.5 w-3.5" :class="{ 'text-white': $route.path === item.href }" />
              </div>
              <span class="font-medium text-sm">{{ item.name }}</span>
              <div v-if="$route.path === item.href" class="absolute right-2 w-1.5 h-1.5 bg-white rounded-full"></div>
            </router-link>
          </div>
        </div>
      </nav>

      <!-- Change Account Section -->
      <div class="px-4 pb-4">
        <button
          @click="showChangeAccountModal"
          class="w-full flex items-center space-x-3 px-4 py-3 rounded-xl text-gray-700 hover:bg-gradient-to-r hover:from-gray-50 hover:to-gray-100 hover:text-gray-900 transition-all duration-200 border border-gray-200/50 hover:border-gray-300 hover:shadow-sm group"
        >
          <div class="flex items-center justify-center w-8 h-8 rounded-lg bg-gray-100 group-hover:bg-gray-200 transition-colors duration-200">
            <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7h12m0 0l-4-4m4 4l-4 4m0 6H4m0 0l4 4m-4-4l4-4" />
            </svg>
          </div>
          <span class="font-medium text-sm">Change Account</span>
        </button>
      </div>

      <!-- Footer -->
      <div class="p-4 border-t border-gray-200/50 bg-gradient-to-r from-gray-50 to-gray-100/50">
        <div class="flex items-center space-x-3">
          <div class="relative">
            <div class="w-10 h-10 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-xl flex items-center justify-center shadow-sm">
              <span class="text-white text-sm font-bold">
                {{ userInitials }}
              </span>
            </div>
            <div class="absolute -bottom-1 -right-1 w-4 h-4 bg-green-400 rounded-full border-2 border-white"></div>
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-sm font-semibold text-gray-900 truncate">
              {{ userName }}
            </p>
            <p class="text-xs text-gray-600 truncate">
              {{ userEmail }}
            </p>
          </div>
        </div>
      </div>
    </div>

    <!-- Change Account Modal -->
    <Modal
      :is-open="showChangeAccountModalFlag"
      title="Change Account"
      @close="closeChangeAccountModal"
      size="lg"
    >
      <div v-if="showChangeAccountModalFlag" class="py-4">
        <div v-if="loadingAccounts" class="text-center py-8">
          <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600 mx-auto mb-4"></div>
          <p class="text-gray-600">Loading accounts...</p>
        </div>

        <div v-else-if="availableAccounts.length === 0" class="text-center py-8">
          <div class="text-gray-400 mb-4">
            <svg class="h-12 w-12 mx-auto" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
            </svg>
          </div>
          <h3 class="text-lg font-medium text-gray-900 mb-2">No Other Accounts Found</h3>
          <p class="text-gray-600">You don't have any other staff accounts available.</p>
        </div>

        <div v-else class="space-y-4">
          <h3 class="text-lg font-medium text-gray-900 mb-4">
            Available Staff Accounts
          </h3>
          
          <div
            v-for="account in availableAccounts"
            :key="account.id"
            class="border border-gray-200 rounded-lg p-4 hover:border-indigo-300 hover:bg-indigo-50 transition-all duration-200 cursor-pointer"
            :class="{ 'border-indigo-500 bg-indigo-50': selectedAccount?.id === account.id }"
            @click="selectAccountForSwitch(account)"
          >
            <div class="flex items-center justify-between">
              <div class="flex items-center space-x-4">
                <div class="w-10 h-10 bg-indigo-100 rounded-full flex items-center justify-center">
                  <span class="text-indigo-600 text-sm font-medium">
                    {{ account.university?.name?.charAt(0) || 'U' }}
                  </span>
                </div>
                <div>
                  <h4 class="font-medium text-gray-900">{{ account.university?.name }}</h4>
                  <p class="text-sm text-gray-600">{{ account.role?.name || 'No role assigned' }}</p>
                  <p class="text-xs text-gray-500">
                    {{ account.account_type }} • {{ account.department || 'No department' }}
                  </p>
                </div>
              </div>
              
              <div class="flex items-center space-x-2">
                <div
                  v-if="selectedAccount?.id === account.id"
                  class="w-5 h-5 bg-indigo-600 rounded-full flex items-center justify-center"
                >
                  <svg class="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                  </svg>
                </div>
                <div
                  v-else
                  class="w-5 h-5 border-2 border-gray-300 rounded-full"
                ></div>
              </div>
            </div>
          </div>
        </div>

        <div class="flex justify-end space-x-3 pt-4 border-t border-gray-200 mt-6">
          <ButtonComponent variant="secondary" @click="closeChangeAccountModal">
            Cancel
          </ButtonComponent>
          <ButtonComponent
            @click="switchToSelectedAccount"
            :disabled="!selectedAccount || switchingAccount"
            :loading="switchingAccount"
          >
            Switch Account
          </ButtonComponent>
        </div>

        <div v-if="error" class="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
          <p class="text-red-600 text-sm">{{ error }}</p>
        </div>
      </div>
    </Modal>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import Modal from '@/components/ui/Modal.vue'
import Button from '@/components/ui/Button.vue'
import api from '@/services/api'
import { 
  HomeIcon, 
  BuildingOfficeIcon, 
  CalendarIcon, 
  AcademicCapIcon, 
  BookOpenIcon, 
  UserGroupIcon, 
  UsersIcon, 
  ShieldCheckIcon, 
  DocumentTextIcon, 
  CogIcon, 
  CurrencyDollarIcon, 
  UserIcon, 
  AdjustmentsHorizontalIcon,
  ChevronDownIcon,
  ChevronRightIcon,
  BuildingLibraryIcon,
  UserCircleIcon,
  ChartBarIcon,
  ExclamationTriangleIcon,
  ClipboardDocumentCheckIcon,
  BriefcaseIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'Sidebar',
  components: {
    Modal,
    ButtonComponent: Button,
    HomeIcon,
    BuildingOfficeIcon,
    CalendarIcon,
    AcademicCapIcon,
    BookOpenIcon,
    UserGroupIcon,
    UsersIcon,
    ShieldCheckIcon,
    DocumentTextIcon,
    CogIcon,
    CurrencyDollarIcon,
    UserIcon,
    AdjustmentsHorizontalIcon,
    ChevronDownIcon,
    ChevronRightIcon,
    BuildingLibraryIcon,
    UserCircleIcon,
    ChartBarIcon,
    ExclamationTriangleIcon,
    ClipboardDocumentCheckIcon,
    BriefcaseIcon
  },
  props: {
    isOpen: {
      type: Boolean,
      default: false
    },
    activeAccount: {
      type: Object,
      default: null
    },
    user: {
      type: Object,
      default: null
    }
  },
  emits: ['close'],
  setup(props) {
    const route = useRoute()
    const authStore = useAuthStore()

    // Change Account Modal State
    const showChangeAccountModalFlag = ref(false)
    const availableAccounts = ref([])
    const selectedAccount = ref(null)
    const loadingAccounts = ref(false)
    const switchingAccount = ref(false)
    const error = ref('')

    // Accordion State
    const academicSettingsExpanded = ref(false)
    const programsSettingsExpanded = ref(false)
    const applicationsSettingsExpanded = ref(false)
    const branchSettingsExpanded = ref(false)
    const userSettingsExpanded = ref(false)

    // Main Navigation - Core functionality
    const mainNavigation = [
      { name: 'Dashboard', href: '/dashboard', iconComponent: 'HomeIcon' },
      { name: 'Student Management', href: '/dashboard/student-management', iconComponent: 'UserGroupIcon' },
      { name: 'Program Management', href: '/dashboard/program-management', iconComponent: 'BookOpenIcon' },
      { name: 'Applications', href: '/dashboard/applications', iconComponent: 'DocumentTextIcon' },
      { name: 'Finance', href: '/dashboard/finance', iconComponent: 'CurrencyDollarIcon' },
    ]

    // Academic Management Navigation - Schools, Departments, Courses, Faculty, etc.
    const academicNavigation = [
      { name: 'Academic Hub', href: '/dashboard/academic-management', iconComponent: 'AcademicCapIcon' },
      { name: 'Faculty', href: '/dashboard/faculty', iconComponent: 'AcademicCapIcon' },
      { name: 'Schools', href: '/dashboard/schools', iconComponent: 'BuildingLibraryIcon' },
      { name: 'Departments', href: '/dashboard/departments', iconComponent: 'BuildingOfficeIcon' },
      { name: 'Courses', href: '/dashboard/courses', iconComponent: 'BookOpenIcon' },
      { name: 'Faculty Staff', href: '/dashboard/faculty-staff', iconComponent: 'UserGroupIcon' },
      { name: 'Staff', href: '/dashboard/staff', iconComponent: 'BriefcaseIcon' },
      { name: 'Buildings & Rooms', href: '/dashboard/buildings', iconComponent: 'BuildingOffice2Icon' },
      { name: 'Academic Terms', href: '/dashboard/academic-terms', iconComponent: 'CalendarIcon' },
      { name: 'Course Sections', href: '/dashboard/course-sections', iconComponent: 'RectangleGroupIcon' },
      { name: 'Program Versions', href: '/dashboard/program-versions', iconComponent: 'DocumentDuplicateIcon' },
      { name: 'Enrollments', href: '/dashboard/enrollments', iconComponent: 'UserPlusIcon' },
      { name: 'Grades', href: '/dashboard/grades', iconComponent: 'ChartBarIcon' },
    ]

    // Programs Navigation - Programs and courses management (now consolidated into Program Management hub)
    const programsNavigation = [
      { name: 'Program Management Hub', href: '/dashboard/program-management', iconComponent: 'BookOpenIcon' },
      { name: 'Legacy Programs', href: '/dashboard/programs', iconComponent: 'BookOpenIcon' },
      { name: 'Legacy Intakes', href: '/dashboard/program-intakes', iconComponent: 'CalendarIcon' },
      { name: 'Legacy Requirements', href: '/dashboard/program-requirements', iconComponent: 'DocumentTextIcon' },
      { name: 'Legacy Enrollments', href: '/dashboard/program-enrollments', iconComponent: 'UserGroupIcon' },
      { name: 'Legacy Enrollment Requirements', href: '/dashboard/enrollment-requirements', iconComponent: 'ShieldCheckIcon' },
    ]

    // Applications Navigation - Application processing and admission management (now enhanced hub)
    const applicationsNavigation = [
      { name: 'Applications Hub', href: '/dashboard/applications', iconComponent: 'DocumentTextIcon' },
      { name: 'Legacy Admissions', href: '/dashboard/admissions', iconComponent: 'AcademicCapIcon' },
      { name: 'Legacy Academic Records', href: '/dashboard/academic-records', iconComponent: 'BookOpenIcon' },
      { name: 'Scholarships & Aid', href: '/dashboard/scholarships', iconComponent: 'CurrencyDollarIcon' },
      { name: 'Auto-Processing', href: '/dashboard/auto-processing', iconComponent: 'AdjustmentsHorizontalIcon' },
      { name: 'Analytics & Reports', href: '/dashboard/analytics', iconComponent: 'ChartBarIcon' },
      { name: 'Legacy Guardians', href: '/dashboard/guardians', iconComponent: 'UserGroupIcon' },
    ]

    // Branch Settings - University branch specific settings
    const branchSettingsNavigation = [
      { name: 'Intakes', href: '/dashboard/intakes', iconComponent: 'AcademicCapIcon' },
      { name: 'Accounts and Roles', href: '/dashboard/accounts-and-roles', iconComponent: 'UserGroupIcon' },
      { name: 'Permissions', href: '/dashboard/permissions', iconComponent: 'ShieldCheckIcon' },
      { name: 'Minimum Reporting Requirements', href: '/dashboard/minimum-reporting-requirements', iconComponent: 'DocumentTextIcon' },
    ]

    // User Settings - User and account management
    const userSettingsNavigation = [
      { name: 'Account Management', href: '/dashboard/account-management', iconComponent: 'UserIcon' },
      { name: 'Settings', href: '/dashboard/settings', iconComponent: 'CogIcon' },
      { name: 'Complaints', href: '/dashboard/complaints', iconComponent: 'ExclamationTriangleIcon' },
      { name: 'Setup Readiness', href: '/dashboard/setup-readiness', iconComponent: 'ClipboardDocumentCheckIcon' },
    ]

    const glassmorphismStyle = {
      borderRadius: '0 10px 10px 0',
      border: '2px solid rgba(255, 255, 255, 0.60)',
      borderLeft: 'none',
      background: 'linear-gradient(97deg, rgba(239, 239, 239, 0.52) 0%, rgba(239, 239, 239, 0.09) 95.92%)',
      boxShadow: '0 4px 4px 0 rgba(0, 0, 0, 0.25)',
      backdropFilter: 'blur(2px)'
    }

    const sidebarClasses = computed(() => {
      return [
        'fixed inset-y-0 left-0 z-50 w-72 transform transition-all duration-300 ease-in-out flex flex-col h-full',
        props.isOpen ? 'translate-x-0' : '-translate-x-full',
        'lg:translate-x-0 lg:static lg:inset-0 lg:h-full'
      ].join(' ')
    })

    const navLinkClasses = (href) => {
      const isActive = route.path === href
      return isActive
        ? 'bg-gradient-to-r from-indigo-500 to-purple-600 text-white shadow-lg border border-indigo-400/30'
        : 'text-gray-600 hover:bg-gradient-to-r hover:from-indigo-50 hover:to-purple-50 hover:text-indigo-700'
    }

    const userInitials = computed(() => {
      if (!props.user) return 'U'
      const firstName = props.user.first_name || ''
      const lastName = props.user.last_name || ''
      return (firstName.charAt(0) + lastName.charAt(0)).toUpperCase() || 'U'
    })

    const userName = computed(() => {
      if (!props.user) return 'User'
      return props.user.full_name || `${props.user.first_name || ''} ${props.user.last_name || ''}`.trim() || 'User'
    })

    const userEmail = computed(() => {
      return props.user?.email || 'user@example.com'
    })

    const isMobile = computed(() => {
      return window.innerWidth < 768
    })

    // Change Account Functions
    const showChangeAccountModal = async () => {
      showChangeAccountModalFlag.value = true
      error.value = ''
      selectedAccount.value = null
      
      try {
        loadingAccounts.value = true

        // Get all staff accounts for the user
        const response = await api.get('/sessionless/user-accounts/', {
          params: {
            account_type: 'staff',
            status: 'active'
          }
        })
        
        // Filter out the current active account
        availableAccounts.value = response.data.accounts.filter(
          account => account.id !== props.activeAccount?.id
        )
        
      } catch (err) {
        console.error('Error fetching accounts:', err)
        error.value = 'Failed to load accounts. Please try again.'
        availableAccounts.value = []
      } finally {
        loadingAccounts.value = false
      }
    }

    const closeChangeAccountModal = () => {
      showChangeAccountModalFlag.value = false
      selectedAccount.value = null
      error.value = ''
    }

    const selectAccountForSwitch = (account) => {
      selectedAccount.value = account
    }

    const switchToSelectedAccount = async () => {
      if (!selectedAccount.value) return
      
      try {
        switchingAccount.value = true
        error.value = ''
        
        const result = await authStore.switchAccount(selectedAccount.value.id)
        
        if (result.success) {
          // Update localStorage with the new account
          localStorage.setItem('selected_account_id', selectedAccount.value.id)
          localStorage.setItem('selected_university_id', selectedAccount.value.university.id)
          localStorage.setItem('selected_university', JSON.stringify(selectedAccount.value.university))
          
          closeChangeAccountModal()
          
          // Refresh the page to update the UI with new account data
          window.location.reload()
        } else {
          error.value = result.error || 'Failed to switch account. Please try again.'
        }
        
      } catch (err) {
        console.error('Error switching account:', err)
        error.value = 'Failed to switch account. Please try again.'
      } finally {
        switchingAccount.value = false
      }
    }

    // Accordion Toggle Functions
    const toggleAcademicSettings = () => {
      academicSettingsExpanded.value = !academicSettingsExpanded.value
    }

    const toggleProgramsSettings = () => {
      programsSettingsExpanded.value = !programsSettingsExpanded.value
    }

    const toggleBranchSettings = () => {
      branchSettingsExpanded.value = !branchSettingsExpanded.value
    }

    const toggleUserSettings = () => {
      userSettingsExpanded.value = !userSettingsExpanded.value
    }

    const toggleApplicationsSettings = () => {
      applicationsSettingsExpanded.value = !applicationsSettingsExpanded.value
    }

    return {
      mainNavigation,
      academicNavigation,
      programsNavigation,
      applicationsNavigation,
      branchSettingsNavigation,
      userSettingsNavigation,
      sidebarClasses,
      glassmorphismStyle,
      navLinkClasses,
      userInitials,
      userName,
      userEmail,
      isMobile,
      // Accordion State
      academicSettingsExpanded,
      programsSettingsExpanded,
      applicationsSettingsExpanded,
      branchSettingsExpanded,
      userSettingsExpanded,
      toggleAcademicSettings,
      toggleProgramsSettings,
      toggleApplicationsSettings,
      toggleBranchSettings,
      toggleUserSettings,
      // Change Account Modal
      showChangeAccountModalFlag,
      availableAccounts,
      selectedAccount,
      loadingAccounts,
      switchingAccount,
      error,
      showChangeAccountModal,
      closeChangeAccountModal,
      selectAccountForSwitch,
      switchToSelectedAccount
    }
  }
}
</script>
