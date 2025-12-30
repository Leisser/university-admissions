<template>
  <div class="h-full space-y-8">
      <!-- Welcome Section -->
      <div class="bg-gradient-to-r from-indigo-500 to-purple-600 rounded-2xl p-10 text-white relative overflow-hidden">
        <div class="absolute inset-0 dot-pattern opacity-20"></div>
        <div class="relative z-10">
          <h1 class="text-4xl font-bold mb-3">Welcome back, {{ userFullName }}!</h1>
          <p class="text-indigo-100 text-xl mb-6">Here's your academic journey overview and application status.</p>
          <div class="flex items-center space-x-4 text-base">
            <span class="bg-white/20 px-4 py-2 rounded-full">
              {{ activeAccount?.university?.name }}
            </span>
            <span class="bg-white/20 px-4 py-2 rounded-full">
              {{ activeAccount?.account_type?.toUpperCase() }}
            </span>
          </div>
        </div>
      </div>

      <!-- Stats Grid -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
        <StatsCard
          title="Total Applications"
          :value="stats.applications"
          :change="12.5"
          color="blue"
          :icon="DocumentTextIcon"
          trend="+2 this week"
          @click="navigateToApplications"
          class="cursor-pointer hover:scale-105 transition-transform"
        />
        <StatsCard
          title="Accepted"
          :value="stats.accepted"
          :change="8.2"
          color="green"
          :icon="CheckCircleIcon"
          trend="+1 this week"
          @click="navigateToAcceptedApplications"
          class="cursor-pointer hover:scale-105 transition-transform"
        />
        <StatsCard
          title="Pending Review"
          :value="stats.pending"
          :change="-2.1"
          color="yellow"
          :icon="ClockIcon"
          trend="+0 this week"
          @click="navigateToPendingApplications"
          class="cursor-pointer hover:scale-105 transition-transform"
        />
        <StatsCard
          title="Documents"
          :value="stats.documents"
          :change="15.3"
          color="purple"
          :icon="FolderIcon"
          trend="+3 this week"
          @click="navigateToDocuments"
          class="cursor-pointer hover:scale-105 transition-transform"
        />
      </div>

      <!-- Main Content Grid -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <!-- Recent Applications -->
        <div class="lg:col-span-2">
          <Card>
            <div class="card-header">
              <div class="flex items-center justify-between">
                <h3 class="text-lg font-semibold text-gray-900">Recent Applications</h3>
                <router-link
                  to="/applications"
                  class="text-sm text-primary-600 hover:text-primary-500 font-medium"
                >
                  View all
                </router-link>
              </div>
            </div>
            <div class="card-body">
              <div v-if="recentApplications.length === 0" class="text-center py-8">
                <DocumentTextIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p class="text-gray-500">No applications yet</p>
                <router-link
                  to="/applications/create"
                  class="mt-4 inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-primary-600 bg-primary-100 hover:bg-primary-200"
                >
                  Create Application
                </router-link>
              </div>
              <div v-else class="space-y-4">
                <div
                  v-for="application in recentApplications"
                  :key="application.id"
                  class="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200"
                >
                  <div class="flex items-center">
                    <div class="p-2 bg-primary-100 rounded-lg">
                      <DocumentTextIcon class="h-5 w-5 text-primary-600" />
                    </div>
                    <div class="ml-4">
                      <p class="text-sm font-medium text-gray-900">
                        {{ application.program.name }}
                      </p>
                      <p class="text-sm text-gray-500">
                        {{ application.university.name }} • {{ application.intake.name }}
                      </p>
                    </div>
                  </div>
                  <div class="flex items-center space-x-3">
                    <Badge :variant="getStatusVariant(application.status)">
                      {{ getStatusText(application.status) }}
                    </Badge>
                    <router-link
                      :to="`/applications/${application.id}`"
                      class="text-primary-600 hover:text-primary-500"
                    >
                      <ChevronRightIcon class="h-5 w-5" />
                    </router-link>
                  </div>
                </div>
              </div>
            </div>
          </Card>
        </div>

        <!-- Quick Actions & Notifications -->
        <div class="space-y-6">
          <!-- Quick Actions -->
          <Card>
            <div class="card-header">
              <h3 class="text-lg font-semibold text-gray-900">Quick Actions</h3>
            </div>
            <div class="card-body">
              <div class="space-y-3">
                <router-link
                  to="/applications/create"
                  class="flex items-center p-3 text-sm text-gray-700 hover:bg-gray-50 rounded-lg transition-colors duration-200"
                >
                  <PlusIcon class="h-5 w-5 mr-3 text-primary-600" />
                  Create New Application
                </router-link>
                <router-link
                  to="/documents"
                  class="flex items-center p-3 text-sm text-gray-700 hover:bg-gray-50 rounded-lg transition-colors duration-200"
                >
                  <FolderIcon class="h-5 w-5 mr-3 text-primary-600" />
                  Upload Documents
                </router-link>
                <router-link
                  to="/payments"
                  class="flex items-center p-3 text-sm text-gray-700 hover:bg-gray-50 rounded-lg transition-colors duration-200"
                >
                  <CreditCardIcon class="h-5 w-5 mr-3 text-primary-600" />
                  Make Payment
                </router-link>
                <router-link
                  to="/profile"
                  class="flex items-center p-3 text-sm text-gray-700 hover:bg-gray-50 rounded-lg transition-colors duration-200"
                >
                  <UserIcon class="h-5 w-5 mr-3 text-primary-600" />
                  Update Profile
                </router-link>
              </div>
            </div>
          </Card>

          <!-- Recent Notifications -->
          <Card>
            <div class="card-header">
              <div class="flex items-center justify-between">
                <h3 class="text-lg font-semibold text-gray-900">Notifications</h3>
                <router-link
                  to="/notifications"
                  class="text-sm text-primary-600 hover:text-primary-500 font-medium"
                >
                  View all
                </router-link>
              </div>
            </div>
            <div class="card-body">
              <div v-if="notifications.length === 0" class="text-center py-4">
                <BellIcon class="h-8 w-8 text-gray-400 mx-auto mb-2" />
                <p class="text-sm text-gray-500">No notifications</p>
              </div>
              <div v-else class="space-y-3">
                <div
                  v-for="notification in notifications"
                  :key="notification.id"
                  class="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg"
                >
                  <div class="flex-shrink-0">
                    <div :class="[
                      'h-2 w-2 rounded-full mt-2',
                      notification.type === 'success' ? 'bg-success-500' :
                      notification.type === 'warning' ? 'bg-warning-500' :
                      notification.type === 'error' ? 'bg-error-500' : 'bg-primary-500'
                    ]"></div>
                  </div>
                  <div class="flex-1 min-w-0">
                    <p class="text-sm font-medium text-gray-900">{{ notification.title }}</p>
                    <p class="text-sm text-gray-500">{{ notification.message }}</p>
                    <p class="text-xs text-gray-400 mt-1">{{ formatDate(notification.created_at) }}</p>
                  </div>
                </div>
              </div>
            </div>
          </Card>
        </div>
      </div>

      <!-- Application Progress -->
      <Card v-if="currentApplication">
        <div class="card-header">
          <h3 class="text-lg font-semibold text-gray-900">Application Progress</h3>
        </div>
        <div class="card-body">
          <div class="mb-4">
            <div class="flex justify-between text-sm text-gray-600 mb-2">
              <span>{{ currentApplication.program.name }}</span>
              <span>{{ currentApplication.completion_percentage }}% Complete</span>
            </div>
            <ProgressBar
              :value="currentApplication.completion_percentage"
              :max="100"
              variant="primary"
              size="lg"
            />
          </div>
          <div class="grid grid-cols-1 md:grid-cols-3 gap-6 text-sm">
            <div class="text-center">
              <p class="font-medium text-gray-900">{{ currentApplication.required_documents }}</p>
              <p class="text-gray-500">Required Documents</p>
            </div>
            <div class="text-center">
              <p class="font-medium text-gray-900">{{ currentApplication.uploaded_documents }}</p>
              <p class="text-gray-500">Uploaded Documents</p>
            </div>
            <div class="text-center">
              <p class="font-medium text-gray-900">{{ currentApplication.missing_documents }}</p>
              <p class="text-gray-500">Missing Documents</p>
            </div>
          </div>
        </div>
      </Card>
    </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useToast } from 'vue-toastification'
import {
  AcademicCapIcon,
  DocumentTextIcon,
  CheckCircleIcon,
  ClockIcon,
  FolderIcon,
  PlusIcon,
  CreditCardIcon,
  UserIcon,
  BellIcon,
  ChevronRightIcon
} from '@heroicons/vue/24/outline'

import Card from '@/components/ui/Card.vue'
import Badge from '@/components/ui/Badge.vue'
import ProgressBar from '@/components/ui/ProgressBar.vue'
import StatsCard from '@/components/ui/StatsCard.vue'
import { applicationsAPI } from '@/services/api'

export default {
  name: 'Dashboard',
  components: {
    AcademicCapIcon,
    DocumentTextIcon,
    CheckCircleIcon,
    ClockIcon,
    FolderIcon,
    PlusIcon,
    CreditCardIcon,
    UserIcon,
    BellIcon,
    ChevronRightIcon,
    Card,
    Badge,
    ProgressBar,
    StatsCard
  },
  setup() {
    const authStore = useAuthStore()
    const toast = useToast()

    // State
    const stats = ref({
      applications: 0,
      accepted: 0,
      pending: 0,
      documents: 0
    })
    const recentApplications = ref([])
    const currentApplication = ref(null)
    const notifications = ref([])

    // Computed
    const userFullName = computed(() => authStore.userFullName)
    const activeAccount = computed(() => authStore.activeAccount)

    // Methods
    const fetchDashboardData = async () => {
      try {
        // Fetch applications
        const applicationsResponse = await applicationsAPI.getAll()
        const applications = applicationsResponse.data.results || applicationsResponse.data
        
        // Calculate stats
        stats.value = {
          applications: applications.length,
          accepted: applications.filter(app => app.status === 'accepted').length,
          pending: applications.filter(app => ['submitted', 'under_review', 'shortlisted'].includes(app.status)).length,
          documents: applications.reduce((total, app) => total + (app.documents?.length || 0), 0)
        }

        // Get recent applications
        recentApplications.value = applications.slice(0, 5)

        // Get current application (most recent draft or submitted)
        const current = applications.find(app => 
          app.status === 'draft' || app.status === 'submitted'
        )
        if (current) {
          currentApplication.value = {
            ...current,
            completion_percentage: calculateCompletionPercentage(current),
            required_documents: getRequiredDocumentsCount(current),
            uploaded_documents: current.documents?.length || 0,
            missing_documents: getMissingDocumentsCount(current)
          }
        }

        // Fetch real notifications from API
        try {
          const notificationsResponse = await fetch('/api/notifications/', {
            credentials: 'include'
          })
          if (notificationsResponse.ok) {
            const notificationsData = await notificationsResponse.json()
            notifications.value = notificationsData.results || notificationsData || []
          }
        } catch (error) {
          console.log('Notifications not available:', error)
          notifications.value = []
        }

      } catch (error) {
        console.error('Failed to fetch dashboard data:', error)
        toast.error('Failed to load dashboard data')
      }
    }

    const calculateCompletionPercentage = (application) => {
      // Calculate based on actual application data
      let completed = 0
      let total = 0

      // Check personal info
      if (application.first_name && application.last_name && application.email) completed++
      total++

      // Check academic info
      if (application.previous_institution && application.gpa) completed++
      total++

      // Check documents
      if (application.documents && application.documents.length > 0) completed++
      total++

      // Check payment
      if (application.application_fee_paid) completed++
      total++

      return total > 0 ? Math.round((completed / total) * 100) : 0
    }

    const getRequiredDocumentsCount = (application) => {
      // Get from program requirements if available
      return application.program?.required_documents_count || 8
    }

    const getMissingDocumentsCount = (application) => {
      const required = getRequiredDocumentsCount(application)
      const uploaded = application.documents?.length || 0
      return Math.max(0, required - uploaded)
    }

    const getStatusVariant = (status) => {
      const variants = {
        draft: 'default',
        submitted: 'info',
        under_review: 'warning',
        shortlisted: 'primary',
        accepted: 'success',
        rejected: 'error',
        waitlisted: 'warning'
      }
      return variants[status] || 'default'
    }

    const getStatusText = (status) => {
      const texts = {
        draft: 'Draft',
        submitted: 'Submitted',
        under_review: 'Under Review',
        shortlisted: 'Shortlisted',
        accepted: 'Accepted',
        rejected: 'Rejected',
        waitlisted: 'Waitlisted'
      }
      return texts[status] || status
    }

    const formatDate = (date) => {
      return new Date(date).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    // Navigation methods
    const navigateToApplications = () => {
      // This will be handled by router-link in the template
    }

    const navigateToAcceptedApplications = () => {
      // Navigate to applications with accepted filter
      // This could be implemented with query parameters
    }

    const navigateToPendingApplications = () => {
      // Navigate to applications with pending filter
      // This could be implemented with query parameters
    }

    const navigateToDocuments = () => {
      // This will be handled by router-link in the template
    }

    onMounted(() => {
      fetchDashboardData()
    })

    return {
      stats,
      recentApplications,
      currentApplication,
      notifications,
      userFullName,
      activeAccount,
      getStatusVariant,
      getStatusText,
      formatDate,
      navigateToApplications,
      navigateToAcceptedApplications,
      navigateToPendingApplications,
      navigateToDocuments
    }
  }
}
</script>

<style scoped>
.dot-pattern {
  background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.1'%3E%3Ccircle cx='30' cy='30' r='2'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
}
</style>
