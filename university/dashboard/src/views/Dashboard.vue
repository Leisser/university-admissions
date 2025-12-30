<template>
  <div class="min-h-screen bg-gray-50/30 p-6">
    <!-- Enhanced Welcome Section -->
    <div class="relative overflow-hidden rounded-3xl bg-gradient-to-br from-wine-600 via-purple-600 to-indigo-600 p-8 md:p-12 text-white shadow-2xl mb-8">
      <!-- Dot pattern overlay -->
      <div class="absolute inset-0 dot-pattern opacity-20"></div>
      
      <!-- Content -->
      <div class="relative z-10">
        <div class="flex flex-col md:flex-row md:items-center md:justify-between">
          <div class="flex-1">
            <div class="flex items-center space-x-3 mb-4">
              <div class="w-10 h-10 bg-white/20 rounded-xl flex items-center justify-center backdrop-blur-sm">
                <AcademicCapIcon class="h-5 w-5 text-white" />
              </div>
              <div>
                <h1 class="text-2xl md:text-3xl font-bold mb-2 bg-gradient-to-r from-white to-white/80 bg-clip-text text-transparent">
                  Welcome back, {{ userName }}!
                </h1>
                <p class="text-white/90 text-base md:text-lg font-medium">
                  Here's what's happening with your university management system today.
                </p>
              </div>
            </div>
            
            <!-- Enhanced status badges -->
            <div class="flex flex-wrap items-center gap-3 mt-6">
              <div class="flex items-center space-x-2 bg-white/20 backdrop-blur-sm px-4 py-2 rounded-full border border-white/30">
                <div class="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                <span class="text-sm font-medium">{{ activeAccount?.university?.name || 'UTAMU' }}</span>
              </div>
              <div class="flex items-center space-x-2 bg-white/20 backdrop-blur-sm px-4 py-2 rounded-full border border-white/30">
                <div class="w-2 h-2 bg-blue-400 rounded-full animate-pulse"></div>
                <span class="text-sm font-medium">ADMIN PORTAL</span>
              </div>
              <div class="flex items-center space-x-2 bg-white/20 backdrop-blur-sm px-4 py-2 rounded-full border border-white/30">
                <div class="w-2 h-2 bg-yellow-400 rounded-full animate-pulse"></div>
                <span class="text-sm font-medium">{{ new Date().toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' }) }}</span>
              </div>
            </div>
          </div>
          
          <!-- Quick stats preview -->
          <div class="mt-8 md:mt-0 md:ml-8">
            <div class="grid grid-cols-2 gap-4">
              <div class="bg-white/10 backdrop-blur-sm rounded-2xl p-4 border border-white/20">
                <div class="text-xl font-bold">{{ stats.applications }}</div>
                <div class="text-xs text-white/80">Applications</div>
              </div>
              <div class="bg-white/10 backdrop-blur-sm rounded-2xl p-4 border border-white/20">
                <div class="text-xl font-bold">{{ stats.students }}</div>
                <div class="text-xs text-white/80">Students</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Enhanced Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <div 
        v-for="(stat, index) in statsData" 
        :key="stat.title"
        class="cursor-pointer"
        @click="stat.action"
      >
        <StatsCard
          :title="stat.title"
          :value="stat.value"
          :change="stat.change"
          :color="stat.color"
          :icon="stat.icon"
          :trend="stat.trend"
          class="h-full"
        />
      </div>
    </div>

    <!-- Main Content Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
      <!-- Enhanced Recent Activity -->
      <div class="lg:col-span-2">
        <Card title="Recent Activity" :icon="DocumentTextIcon" variant="elevated" class="h-full">
          <template #actions>
            <Button variant="outline" size="sm" @click="navigateToApplications" class="group">
              <span class="group-hover:translate-x-1 transition-transform duration-200">View All</span>
              <ArrowRightIcon class="ml-1 h-4 w-4 group-hover:translate-x-1 transition-transform duration-200" />
            </Button>
          </template>
          
          <!-- Enhanced loading state -->
          <div v-if="loading" class="space-y-4">
            <div v-for="i in 3" :key="i" class="animate-pulse">
              <div class="flex items-center justify-between p-6 bg-gradient-to-r from-gray-50/50 to-gray-100/30 rounded-2xl border border-gray-200/50">
                <div class="flex items-center space-x-4">
                  <div class="w-12 h-12 bg-gradient-to-br from-gray-200 to-gray-300 rounded-2xl animate-pulse"></div>
                  <div class="space-y-2">
                    <div class="h-4 bg-gray-200 rounded-lg w-40 animate-pulse"></div>
                    <div class="h-3 bg-gray-200 rounded-lg w-28 animate-pulse"></div>
                  </div>
                </div>
                <div class="text-right space-y-2">
                  <div class="h-6 bg-gray-200 rounded-full w-24 animate-pulse"></div>
                  <div class="h-3 bg-gray-200 rounded-lg w-20 animate-pulse"></div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- Enhanced empty state -->
          <div v-else-if="recentActivity.length === 0" class="text-center py-12">
            <div class="w-16 h-16 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
              <DocumentTextIcon class="h-8 w-8 text-indigo-400" />
            </div>
            <h3 class="text-base font-semibold text-gray-900 mb-2">No recent activity</h3>
            <p class="text-sm text-gray-500 mb-6">Activity will appear here as users interact with the system.</p>
            <Button variant="outline" @click="navigateToApplications" class="group">
              <PlusIcon class="mr-2 h-4 w-4 group-hover:rotate-90 transition-transform duration-200" />
              Create First Activity
            </Button>
          </div>
          
          <!-- Enhanced activity list -->
          <div v-else class="space-y-3">
            <div 
              v-for="(activity, index) in recentActivity.slice(0, 5)" 
              :key="`${activity.type}-${activity.date}`"
              class="flex items-center justify-between p-6 bg-gradient-to-r from-gray-50/50 to-gray-100/30 rounded-2xl border border-gray-200/50 hover:from-indigo-50/50 hover:to-purple-50/30 hover:border-indigo-200/50 transition-colors duration-300"
            >
              <div class="flex items-center space-x-4">
                <div class="relative">
                  <div class="w-10 h-10 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-xl flex items-center justify-center shadow-lg">
                    <span class="text-white text-xs font-bold">{{ activity.title.charAt(0) }}</span>
                  </div>
                  <div class="absolute -top-1 -right-1 w-4 h-4 bg-green-400 rounded-full border-2 border-white animate-pulse"></div>
                </div>
                <div>
                  <p class="font-medium text-gray-900 text-sm">{{ activity.title }}</p>
                  <p class="text-xs text-gray-600">{{ activity.description }}</p>
                </div>
              </div>
              <div class="text-right">
                <span :class="getStatusClasses(activity.status)" class="px-2 py-1 rounded-full text-xs font-medium shadow-sm">
                  {{ getStatusDisplayName(activity.status) }}
                </span>
                <p class="text-xs text-gray-500 mt-1">{{ formatDate(activity.date) }}</p>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Enhanced Quick Actions -->
      <div class="space-y-6">
        <Card title="Quick Actions" :icon="BoltIcon" variant="elevated" class="h-full">
          <div class="space-y-4">
            <div 
              v-for="(action, index) in quickActions" 
              :key="action.title"
            >
              <Button 
                :variant="action.variant" 
                size="lg" 
                class="w-full justify-start" 
                :icon="action.icon" 
                @click="action.action"
              >
                <div class="flex items-center justify-between w-full">
                  <span>{{ action.title }}</span>
                  <ArrowRightIcon class="h-4 w-4" />
                </div>
              </Button>
            </div>
          </div>
        </Card>

      </div>
    </div>

    <!-- Enhanced Charts Section -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <Card title="Application Trends" :icon="ChartBarIcon" variant="elevated" class="group">
        <div class="h-80 bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 rounded-2xl flex items-center justify-center border border-blue-200/50">
          
          <div class="text-center">
            <div class="w-16 h-16 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg">
              <ChartBarIcon class="h-8 w-8 text-white" />
            </div>
            <h3 class="text-base font-semibold text-gray-900 mb-2">Application Trends</h3>
            <p class="text-sm text-gray-600 mb-6">Interactive chart showing application patterns over time</p>
            <Button variant="outline" size="sm">
              <ChartBarIcon class="mr-2 h-4 w-4" />
              View Analytics
            </Button>
          </div>
        </div>
      </Card>

      <Card title="Program Distribution" :icon="CircleStackIcon" variant="elevated" class="group">
        <div class="h-80 bg-gradient-to-br from-purple-50 via-pink-50 to-wine-50 rounded-2xl flex items-center justify-center border border-purple-200/50">
          <div class="text-center">
            <div class="w-16 h-16 bg-gradient-to-br from-purple-500 to-pink-600 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg">
              <CircleStackIcon class="h-8 w-8 text-white" />
            </div>
            <h3 class="text-base font-semibold text-gray-900 mb-2">Program Distribution</h3>
            <p class="text-sm text-gray-600 mb-6">Visual breakdown of programs by category and enrollment</p>
            <Button variant="outline" size="sm">
              <CircleStackIcon class="mr-2 h-4 w-4" />
              View Details
            </Button>
          </div>
        </div>
      </Card>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/services/api'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import StatsCard from '@/components/ui/StatsCard.vue'
import {
  DocumentTextIcon,
  UserGroupIcon,
  AcademicCapIcon,
  CurrencyDollarIcon,
  BoltIcon,
  PlusIcon,
  UserPlusIcon,
  CogIcon,
  ChartBarIcon,
  CircleStackIcon,
  ArrowRightIcon
} from '@heroicons/vue/24/outline'

const router = useRouter()
const authStore = useAuthStore()

const userName = computed(() => {
  const user = authStore.user
  return user ? `${user.first_name || ''} ${user.last_name || ''}`.trim() || 'User' : 'User'
})

// Enhanced stats data with actions
const statsData = computed(() => [
  {
    title: "Total Applications",
    value: stats.value.applications,
    change: 12.5,
    color: "blue",
    icon: DocumentTextIcon,
    trend: "+24 this week",
    action: navigateToApplications
  },
  {
    title: "Active Students",
    value: stats.value.students,
    change: 8.2,
    color: "green",
    icon: UserGroupIcon,
    trend: "+18 this week",
    action: navigateToStudents
  },
  {
    title: "Programs",
    value: stats.value.programs,
    change: -2.1,
    color: "purple",
    icon: AcademicCapIcon,
    trend: "+3 this week",
    action: navigateToPrograms
  },
  {
    title: "Revenue",
    value: `UGX ${stats.value.revenue.toLocaleString()}`,
    change: 15.3,
    color: "indigo",
    icon: CurrencyDollarIcon,
    trend: "+$12.5k this week",
    action: navigateToFinance
  }
])

// Enhanced quick actions data
const quickActions = computed(() => [
  {
    title: "Create New Program",
    variant: "primary",
    icon: PlusIcon,
    action: navigateToPrograms
  },
  {
    title: "Add Student",
    variant: "outline",
    icon: UserPlusIcon,
    action: navigateToStudents
  },
  {
    title: "View Applications",
    variant: "outline",
    icon: DocumentTextIcon,
    action: navigateToApplications
  },
  {
    title: "System Settings",
    variant: "outline",
    icon: CogIcon,
    action: navigateToSettings
  }
])


// Dashboard data
const stats = ref({
  applications: 0,
  students: 0,
  programs: 0,
  revenue: 0
})

const recentActivity = ref([])

const loading = ref(true)
const error = ref(null)

// Fetch dashboard data
const fetchDashboardData = async () => {
  try {
    loading.value = true
    error.value = null
    
    console.log('Fetching dashboard data...')
    console.log('User authenticated:', authStore.isAuthenticated)
    console.log('User data:', authStore.user)
    
    // Get university_id from user's active account
    let universityId = null
    if (authStore.user && authStore.user.active_account) {
      universityId = authStore.user.active_account.university?.id
    }
    
    console.log('University ID:', universityId)
    
    const params = universityId ? { university_id: universityId } : {}
    const response = await api.get('/admissions/dashboard/statistics-simple/', { params })
    const data = response.data
    
    console.log('Dashboard API response:', data)
    
    // Update stats
    stats.value = {
      applications: data.statistics.applications.total,
      students: data.statistics.students.total,
      programs: data.statistics.programs.total,
      revenue: data.statistics.revenue.total
    }
    
    // Update recent activity
    recentActivity.value = data.recent_activity || []
    
  } catch (err) {
    console.error('Error fetching dashboard data:', err)
    console.error('Error response:', err.response?.data)
    error.value = `Failed to load dashboard data: ${err.response?.data?.error || err.message}`
    
    // Fallback to mock data if API fails
    stats.value = {
      applications: 1247,
      students: 3421,
      programs: 28,
      revenue: 125000
    }
  } finally {
    loading.value = false
  }
}

// Navigation functions
const navigateToApplications = () => {
  router.push('/dashboard/applications')
}

const navigateToStudents = () => {
  router.push('/dashboard/student-management')
}

const navigateToPrograms = () => {
  router.push('/dashboard/programs')
}

const navigateToFinance = () => {
  router.push('/dashboard/finance')
}

const navigateToSettings = () => {
  router.push('/dashboard/settings')
}

const getStatusClasses = (status) => {
  const statusMap = {
    'under_review': 'bg-yellow-100 text-yellow-800',
    'accepted': 'bg-green-100 text-green-800',
    'submitted': 'bg-blue-100 text-blue-800',
    'rejected': 'bg-red-100 text-red-800',
    'draft': 'bg-gray-100 text-gray-800',
    'enrolled': 'bg-green-100 text-green-800'
  }
  return statusMap[status] || 'bg-gray-100 text-gray-800'
}

const getStatusDisplayName = (status) => {
  const statusMap = {
    'under_review': 'Under Review',
    'accepted': 'Accepted',
    'submitted': 'Submitted',
    'rejected': 'Rejected',
    'draft': 'Draft',
    'enrolled': 'Enrolled'
  }
  return statusMap[status] || status
}

const formatDate = (dateString) => {
  if (!dateString) return 'Unknown'
  const date = new Date(dateString)
  const now = new Date()
  const diffMs = now - date
  const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
  const diffDays = Math.floor(diffHours / 24)
  
  if (diffHours < 1) return 'Just now'
  if (diffHours < 24) return `${diffHours}h ago`
  if (diffDays < 7) return `${diffDays}d ago`
  return date.toLocaleDateString()
}


// Load data on mount
onMounted(() => {
  fetchDashboardData()
})
</script>

<style scoped>
.dot-pattern {
  background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.1'%3E%3Ccircle cx='30' cy='30' r='2'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
}
</style>