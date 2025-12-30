<template>
  <div class="space-y-6">
      <!-- Header -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-gray-900">Applications</h1>
          <p class="text-gray-600">Manage your university applications</p>
        </div>
        <Button @click="$router.push('/applications/create')" variant="primary">
          <PlusIcon class="h-5 w-5 mr-2" />
          New Application
        </Button>
      </div>

      <!-- Filters -->
      <Card>
        <div class="p-6">
          <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Select
              v-model="filters.status"
              label="Status"
              :options="statusOptions"
              placeholder="All Statuses"
            />
            <Select
              v-model="filters.university_id"
              label="University Branch"
              :options="universityOptions"
              placeholder="All Universities"
            />
            <Input
              v-model="filters.search"
              label="Search"
              placeholder="Search applications..."
            />
            <div class="flex items-end">
              <Button @click="applyFilters" variant="secondary" class="w-full">
                Apply Filters
              </Button>
            </div>
          </div>
        </div>
      </Card>

      <!-- Applications List -->
      <div v-if="loading" class="flex justify-center py-12">
        <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>

      <div v-else-if="applications.length === 0" class="text-center py-12">
        <DocumentTextIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
        <h3 class="text-lg font-medium text-gray-900 mb-2">No applications found</h3>
        <p class="text-gray-500 mb-6">Get started by creating your first application.</p>
        <Button @click="$router.push('/applications/create')" variant="primary">
          <PlusIcon class="h-5 w-5 mr-2" />
          Create Application
        </Button>
      </div>

      <div v-else class="space-y-4">
        <Card
          v-for="application in applications"
          :key="application.id"
          class="hover:shadow-lg transition-shadow duration-200 cursor-pointer"
          @click="$router.push(`/applications/${application.id}`)"
        >
          <div class="p-6">
            <div class="flex items-center justify-between">
              <div class="flex-1">
                <div class="flex items-center space-x-4">
                  <div class="p-3 bg-primary-100 rounded-lg">
                    <DocumentTextIcon class="h-6 w-6 text-primary-600" />
                  </div>
                  <div>
                    <h3 class="text-lg font-semibold text-gray-900">
                      {{ application.program.name }}
                    </h3>
                    <p class="text-sm text-gray-600">
                      {{ application.university.name }} • {{ application.intake.name }}
                    </p>
                    <p class="text-xs text-gray-500 mt-1">
                      Application #{{ application.application_number }}
                    </p>
                  </div>
                </div>
              </div>
              
              <div class="flex items-center space-x-4">
                <div class="text-right">
                  <Badge :variant="getStatusVariant(application.status)">
                    {{ getStatusText(application.status) }}
                  </Badge>
                  <p class="text-xs text-gray-500 mt-1">
                    {{ formatDate(application.created_at) }}
                  </p>
                </div>
                <ChevronRightIcon class="h-5 w-5 text-gray-400" />
              </div>
            </div>

            <!-- Progress Bar -->
            <div class="mt-4">
              <div class="flex justify-between text-sm text-gray-600 mb-2">
                <span>Application Progress</span>
                <span>{{ application.completion_percentage || 0 }}% Complete</span>
              </div>
              <ProgressBar
                :value="application.completion_percentage || 0"
                :max="100"
                variant="primary"
                size="sm"
              />
            </div>

            <!-- Quick Stats -->
            <div class="mt-4 grid grid-cols-3 gap-4 text-sm">
              <div class="text-center">
                <p class="font-medium text-gray-900">{{ application.required_documents || 0 }}</p>
                <p class="text-gray-500">Required Docs</p>
              </div>
              <div class="text-center">
                <p class="font-medium text-gray-900">{{ application.uploaded_documents || 0 }}</p>
                <p class="text-gray-500">Uploaded</p>
              </div>
              <div class="text-center">
                <p class="font-medium text-gray-900">{{ application.missing_documents || 0 }}</p>
                <p class="text-gray-500">Missing</p>
              </div>
            </div>

            <!-- Actions -->
            <div class="mt-4 flex items-center justify-between">
              <div class="flex space-x-2">
                <Button
                  v-if="application.status === 'draft'"
                  size="sm"
                  variant="primary"
                  @click.stop="submitApplication(application.id)"
                >
                  Submit Application
                </Button>
                <Button
                  v-if="application.status === 'submitted'"
                  size="sm"
                  variant="secondary"
                  @click.stop="withdrawApplication(application.id)"
                >
                  Withdraw
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  @click.stop="$router.push(`/applications/${application.id}`)"
                >
                  View Details
                </Button>
              </div>
              
              <div class="flex items-center space-x-2 text-sm text-gray-500">
                <ClockIcon class="h-4 w-4" />
                <span>{{ getProcessingTime(application) }}</span>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Pagination -->
      <div v-if="applications.length > 0" class="flex justify-center">
        <nav class="flex items-center space-x-2">
          <button
            :disabled="currentPage === 1"
            class="px-3 py-2 text-sm font-medium text-gray-500 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
            @click="currentPage = 1"
          >
            First
          </button>
          <button
            :disabled="currentPage === 1"
            class="px-3 py-2 text-sm font-medium text-gray-500 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
            @click="currentPage--"
          >
            Previous
          </button>
          <span class="px-3 py-2 text-sm font-medium text-gray-700 bg-gray-100 border border-gray-300 rounded-md">
            Page {{ currentPage }} of {{ totalPages }}
          </span>
          <button
            :disabled="currentPage === totalPages"
            class="px-3 py-2 text-sm font-medium text-gray-500 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
            @click="currentPage++"
          >
            Next
          </button>
          <button
            :disabled="currentPage === totalPages"
            class="px-3 py-2 text-sm font-medium text-gray-500 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
            @click="currentPage = totalPages"
          >
            Last
          </button>
        </nav>
      </div>
    </div>
</template>

<script>
import { ref, reactive, onMounted, watch } from 'vue'
import { useToast } from 'vue-toastification'
import { useAuthStore } from '@/stores/auth'
import {
  PlusIcon,
  DocumentTextIcon,
  ChevronRightIcon,
  ClockIcon
} from '@heroicons/vue/24/outline'

import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Badge from '@/components/ui/Badge.vue'
import ProgressBar from '@/components/ui/ProgressBar.vue'
import api, { applicationsAPI, universitiesAPI } from '@/services/api'

export default {
  name: 'Applications',
  components: {
    PlusIcon,
    DocumentTextIcon,
    ChevronRightIcon,
    ClockIcon,
    Card,
    Button,
    Input,
    Select,
    Badge,
    ProgressBar
  },
  setup() {
    const toast = useToast()
    const authStore = useAuthStore()

    // State
    const applications = ref([])
    const loading = ref(true)
    const currentPage = ref(1)
    const totalPages = ref(1)
    const universityOptions = ref([])

    // Filters
    const filters = reactive({
      status: '',
      university_id: '',
      search: ''
    })

    // Status options
    const statusOptions = [
      { value: '', label: 'All Statuses' },
      { value: 'draft', label: 'Draft' },
      { value: 'submitted', label: 'Submitted' },
      { value: 'under_review', label: 'Under Review' },
      { value: 'shortlisted', label: 'Shortlisted' },
      { value: 'accepted', label: 'Accepted' },
      { value: 'rejected', label: 'Rejected' },
      { value: 'waitlisted', label: 'Waitlisted' }
    ]

    // Methods
    const fetchApplications = async () => {
      // Check if user is authenticated before making API calls
      if (!authStore.isAuthenticated) {
        console.log('User not authenticated, skipping applications fetch')
        loading.value = false
        return
      }

      loading.value = true
      try {
        const params = {
          page: currentPage.value,
          ...filters
        }
        
        // Use user-specific applications endpoint
        const response = await api.get('/student/applications/')
        const data = response.data
        
        applications.value = data || []
        totalPages.value = 1 // User-specific data doesn't need pagination
        
        // Applications are loaded from API response
        
      } catch (error) {
        console.error('Failed to fetch applications:', error)
        toast.error('Failed to load applications')
      } finally {
        loading.value = false
      }
    }

    const fetchUniversities = async () => {
      try {
        const response = await universitiesAPI.getAll()
        universityOptions.value = [
          { value: '', label: 'All Universities' },
          ...(response.data.results || response.data || []).map(uni => ({
            value: uni.id,
            label: uni.name
          }))
        ]
      } catch (error) {
        console.error('Failed to fetch universities:', error)
      }
    }

    const applyFilters = () => {
      currentPage.value = 1
      fetchApplications()
    }

    const submitApplication = async (applicationId) => {
      try {
        await applicationsAPI.submit(applicationId)
        toast.success('Application submitted successfully!')
        fetchApplications()
      } catch (error) {
        toast.error('Failed to submit application')
      }
    }

    const withdrawApplication = async (applicationId) => {
      if (confirm('Are you sure you want to withdraw this application?')) {
        try {
          await applicationsAPI.withdraw(applicationId)
          toast.success('Application withdrawn successfully!')
          fetchApplications()
        } catch (error) {
          toast.error('Failed to withdraw application')
        }
      }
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
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    const getProcessingTime = (application) => {
      if (!application.submission_date) return 'Not submitted'
      
      const days = Math.floor((new Date() - new Date(application.submission_date)) / (1000 * 60 * 60 * 24))
      return `${days} days`
    }

    // Watchers
    watch(currentPage, () => {
      fetchApplications()
    })

    onMounted(() => {
      // Only fetch data if user is authenticated
      if (authStore.isAuthenticated) {
        fetchApplications()
        fetchUniversities()
      } else {
        loading.value = false
        console.log('User not authenticated, skipping data fetch')
      }
    })

    return {
      applications,
      loading,
      currentPage,
      totalPages,
      universityOptions,
      filters,
      statusOptions,
      applyFilters,
      submitApplication,
      withdrawApplication,
      getStatusVariant,
      getStatusText,
      formatDate,
      getProcessingTime
    }
  }
}
</script>
