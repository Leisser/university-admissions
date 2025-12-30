<template>
  <div class="min-h-screen bg-gray-50/30 p-6">
    <!-- Enhanced Header -->
    <div class="flex items-center justify-between mb-8">
      <div>
        <h1 class="text-xl font-bold text-gray-900">Application Processing & Review</h1>
        <p class="text-sm text-gray-600">Manage applications, reviews, documents, and analytics</p>
      </div>
      <div class="flex items-center space-x-3">
        <button
          @click="refreshAllData"
          class="flex items-center px-4 py-2 text-sm font-medium text-gray-700 bg-white/80 border border-wine-200/50 rounded-xl hover:bg-wine-50/80 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-wine-500/20 backdrop-blur-sm transition-all duration-200"
        >
          <ArrowPathIcon class="w-4 h-4 mr-2" />
          Refresh
        </button>
      </div>
    </div>

    <!-- Enhanced Success Message -->
    <div v-if="successMessage" class="mb-6 p-4 bg-gradient-to-r from-green-50 to-emerald-50 border border-green-200/50 rounded-2xl backdrop-blur-sm">
      <div class="flex">
        <div class="flex-shrink-0">
          <CheckCircleIcon class="w-5 h-5 text-green-500" />
        </div>
        <div class="ml-3">
          <p class="text-sm font-medium text-green-800">{{ successMessage }}</p>
        </div>
      </div>
    </div>

    <!-- Enhanced Stats Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <div class="bg-white/80 backdrop-blur-sm overflow-hidden shadow-lg rounded-2xl border border-gray-200/50">
        <div class="p-6">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <div class="w-12 h-12 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-xl flex items-center justify-center">
                <DocumentTextIcon class="h-6 w-6 text-white" />
              </div>
            </div>
            <div class="ml-4 w-0 flex-1">
              <dl>
                <dt class="text-xs font-medium text-gray-500 truncate">Total Applications</dt>
                <dd class="text-lg font-bold text-gray-900">{{ stats.statistics?.applications?.total || 0 }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white/80 backdrop-blur-sm overflow-hidden shadow-lg rounded-2xl border border-gray-200/50">
        <div class="p-6">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <div class="w-12 h-12 bg-gradient-to-br from-yellow-500 to-orange-600 rounded-xl flex items-center justify-center">
                <ClockIcon class="h-6 w-6 text-white" />
              </div>
            </div>
            <div class="ml-4 w-0 flex-1">
              <dl>
                <dt class="text-xs font-medium text-gray-500 truncate">Under Review</dt>
                <dd class="text-lg font-bold text-gray-900">{{ stats.statistics?.applications?.under_review || 0 }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white/80 backdrop-blur-sm overflow-hidden shadow-lg rounded-2xl border border-gray-200/50">
        <div class="p-6">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <div class="w-12 h-12 bg-gradient-to-br from-green-500 to-emerald-600 rounded-xl flex items-center justify-center">
                <CheckCircleIcon class="h-6 w-6 text-white" />
              </div>
            </div>
            <div class="ml-4 w-0 flex-1">
              <dl>
                <dt class="text-xs font-medium text-gray-500 truncate">Accepted</dt>
                <dd class="text-lg font-bold text-gray-900">{{ stats.statistics?.applications?.accepted || 0 }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white/80 backdrop-blur-sm overflow-hidden shadow-lg rounded-2xl border border-gray-200/50">
        <div class="p-6">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <div class="w-12 h-12 bg-gradient-to-br from-wine-500 to-purple-600 rounded-xl flex items-center justify-center">
                <ChartBarIcon class="h-6 w-6 text-white" />
              </div>
            </div>
            <div class="ml-4 w-0 flex-1">
              <dl>
                <dt class="text-xs font-medium text-gray-500 truncate">Conversion Rate</dt>
                <dd class="text-lg font-bold text-gray-900">{{ stats.statistics?.applications?.conversion_rate || 0 }}%</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Enhanced Tabs -->
    <div class="bg-white/80 backdrop-blur-sm shadow-lg rounded-2xl border border-gray-200/50">
      <div class="border-b border-gray-200/50">
        <nav class="-mb-px flex space-x-8 px-6" aria-label="Tabs">
          <button
            v-for="tab in tabs"
            :key="tab.id"
            @click="activeTab = tab.id"
            :class="[
              activeTab === tab.id
                ? 'border-primary-500 text-primary-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300',
              'whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm'
            ]"
          >
            {{ tab.name }}
            <span v-if="tab.count !== undefined" class="ml-2 bg-gray-100 text-gray-900 py-0.5 px-2.5 rounded-full text-xs">
              {{ tab.count }}
            </span>
          </button>
        </nav>
      </div>

      <!-- Tab Content -->
      <div class="p-6">
        <!-- Applications Tab -->
        <div v-if="activeTab === 'applications'">
          <ApplicationsTab
            :applications="applications"
            :loading="loadingApplications"
            :filters="applicationFilters"
            @apply-filters="applyApplicationFilters"
            @clear-filters="clearApplicationFilters"
            @delete="deleteApplication"
            @submit="submitApplication"
            @approve="approveApplication"
            @reject="rejectApplication"
          />
        </div>

        <!-- Reviews Tab -->
        <div v-if="activeTab === 'reviews'">
          <ReviewsTab
            :reviews="reviews"
            :loading="loadingReviews"
            :filters="reviewFilters"
            @apply-filters="applyReviewFilters"
            @clear-filters="clearReviewFilters"
            @delete="deleteReview"
            @create="createReview"
          />
        </div>

        <!-- Documents Tab -->
        <div v-if="activeTab === 'documents'">
          <DocumentsTab
            :documents="documents"
            :loading="loadingDocuments"
            :filters="documentFilters"
            @apply-filters="applyDocumentFilters"
            @clear-filters="clearDocumentFilters"
            @verify="verifyDocument"
            @download="downloadDocument"
          />
        </div>

        <!-- Analytics Tab -->
        <div v-if="activeTab === 'analytics'">
          <AnalyticsTab
            :analytics="analytics"
            :loading="loadingAnalytics"
            :filters="analyticsFilters"
            @apply-filters="applyAnalyticsFilters"
            @clear-filters="clearAnalyticsFilters"
            @generate-report="generateReport"
          />
        </div>

        <!-- Admissions Tab -->
        <div v-if="activeTab === 'admissions'">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-medium text-gray-900">Admission Management</h2>
            <div class="flex space-x-3">
              <Button @click="exportAdmissions" variant="outline" size="sm">
                <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
                Export
              </Button>
              <Button @click="showCreateAdmissionModal = true" variant="primary">
                <PlusIcon class="h-4 w-4 mr-2" />
                Create Admission
              </Button>
            </div>
          </div>

          <!-- Admissions Content -->
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <!-- Admissions List -->
            <div class="lg:col-span-2">
              <Card>
                <DataTable
                  :columns="admissionColumns"
                  :data="admissions"
                  :loading="loadingAdmissions"
                  :actions="admissionActions"
                />
              </Card>
            </div>

            <!-- Admission Stats -->
            <div class="space-y-6">
              <Card>
                <div class="p-6">
                  <h3 class="text-lg font-medium text-gray-900 mb-4">Admission Statistics</h3>
                  <div class="space-y-4">
                    <div class="flex justify-between">
                      <span class="text-sm text-gray-600">Total Admissions</span>
                      <span class="text-sm font-medium">{{ stats.statistics?.students?.total || 0 }}</span>
                    </div>
                    <div class="flex justify-between">
                      <span class="text-sm text-gray-600">This Month</span>
                      <span class="text-sm font-medium text-green-600">+0</span>
                    </div>
                    <div class="flex justify-between">
                      <span class="text-sm text-gray-600">Acceptance Rate</span>
                      <span class="text-sm font-medium">0%</span>
                    </div>
                    <div class="flex justify-between">
                      <span class="text-sm text-gray-600">Pending Decisions</span>
                      <span class="text-sm font-medium text-yellow-600">0</span>
                    </div>
                  </div>
                </div>
              </Card>

              <Card>
                <div class="p-6">
                  <h3 class="text-lg font-medium text-gray-900 mb-4">Quick Actions</h3>
                  <div class="space-y-3">
                    <Button @click="sendAdmissionLetters" variant="outline" size="sm" class="w-full">
                      Send Admission Letters
                    </Button>
                    <Button @click="processBulkAdmissions" variant="outline" size="sm" class="w-full">
                      Process Bulk Admissions
                    </Button>
                    <Button @click="generateAdmissionReports" variant="outline" size="sm" class="w-full">
                      Generate Reports
                    </Button>
                  </div>
                </div>
              </Card>
            </div>
          </div>
        </div>

        <!-- Document Verification Tab -->
        <div v-if="activeTab === 'document-verification'">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-medium text-gray-900">Document Verification</h2>
            <div class="flex space-x-3">
              <Button @click="exportVerifications" variant="outline" size="sm">
                <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
                Export
              </Button>
              <Button @click="bulkVerifyDocuments" variant="primary">
                <CheckCircleIcon class="h-4 w-4 mr-2" />
                Bulk Verify
              </Button>
            </div>
          </div>

          <!-- Document Verification Content -->
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <!-- Verification List -->
            <div class="lg:col-span-2">
              <Card>
                <DataTable
                  :columns="verificationColumns"
                  :data="pendingVerifications"
                  :loading="loadingVerifications"
                  :actions="verificationActions"
                />
              </Card>
            </div>

            <!-- Verification Stats -->
            <div class="space-y-6">
              <Card>
                <div class="p-6">
                  <h3 class="text-lg font-medium text-gray-900 mb-4">Verification Status</h3>
                  <div class="space-y-4">
                    <div class="flex items-center justify-between p-3 bg-yellow-50 rounded-lg">
                      <div class="flex items-center space-x-2">
                        <div class="w-3 h-3 bg-yellow-500 rounded-full"></div>
                        <span class="text-sm font-medium text-gray-900">Pending</span>
                      </div>
                      <span class="text-sm text-gray-600">0</span>
                    </div>
                    <div class="flex items-center justify-between p-3 bg-green-50 rounded-lg">
                      <div class="flex items-center space-x-2">
                        <div class="w-3 h-3 bg-green-500 rounded-full"></div>
                        <span class="text-sm font-medium text-gray-900">Verified</span>
                      </div>
                      <span class="text-sm text-gray-600">0</span>
                    </div>
                    <div class="flex items-center justify-between p-3 bg-red-50 rounded-lg">
                      <div class="flex items-center space-x-2">
                        <div class="w-3 h-3 bg-red-500 rounded-full"></div>
                        <span class="text-sm font-medium text-gray-900">Rejected</span>
                      </div>
                      <span class="text-sm text-gray-600">0</span>
                    </div>
                  </div>
                </div>
              </Card>

              <Card>
                <div class="p-6">
                  <h3 class="text-lg font-medium text-gray-900 mb-4">Document Types</h3>
                  <div class="space-y-3">
                    <div v-for="docType in documentTypes" :key="docType.type" class="flex items-center justify-between">
                      <div>
                        <p class="text-sm font-medium text-gray-900">{{ docType.name }}</p>
                        <p class="text-xs text-gray-500">{{ docType.description }}</p>
                      </div>
                      <span class="text-sm font-medium text-gray-900">{{ docType.count }}</span>
                    </div>
                  </div>
                </div>
              </Card>
            </div>
          </div>
        </div>

        <!-- Batch Processing Tab -->
        <div v-if="activeTab === 'batch'">
          <BatchProcessingTab
            :batches="batches"
            :loading="loadingBatches"
            :filters="batchFilters"
            @apply-filters="applyBatchFilters"
            @clear-filters="clearBatchFilters"
            @create="createBatch"
            @process="processBatch"
            @delete="deleteBatch"
          />
        </div>
      </div>
    </div>


    <!-- Create Review Modal -->
    <CreateReviewModal
      v-if="showCreateReviewModal"
      :show="showCreateReviewModal"
      :form-data="reviewForm"
      :errors="errors"
      :submitting="submittingReview"
      :applications="applications"
      @close="closeReviewModal"
      @submit="handleReviewSubmit"
    />

    <!-- Create Batch Modal -->
    <CreateBatchModal
      v-if="showCreateBatchModal"
      :show="showCreateBatchModal"
      :form-data="batchForm"
      :errors="errors"
      :submitting="submittingBatch"
      :applications="applications"
      @close="closeBatchModal"
      @submit="handleBatchSubmit"
    />
  </div>
</template>

<script>
import { ref, reactive, onMounted, watch, computed } from 'vue'
import { ArrowPathIcon, PlusIcon, CheckCircleIcon, DocumentTextIcon, ClockIcon, ChartBarIcon, ArrowDownTrayIcon } from '@heroicons/vue/24/outline'
import api from '@/services/api'
import ApplicationsTab from '@/components/applications/ApplicationsTab.vue'
import ReviewsTab from '@/components/applications/ReviewsTab.vue'
import DocumentsTab from '@/components/applications/DocumentsTab.vue'
import AnalyticsTab from '@/components/applications/AnalyticsTab.vue'
import BatchProcessingTab from '@/components/applications/BatchProcessingTab.vue'
import CreateReviewModal from '@/components/applications/CreateReviewModal.vue'
import CreateBatchModal from '@/components/applications/CreateBatchModal.vue'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import DataTable from '@/components/ui/DataTable.vue'

export default {
  name: 'Applications',
  components: {
    ArrowPathIcon,
    PlusIcon,
    CheckCircleIcon,
    DocumentTextIcon,
    ClockIcon,
    ChartBarIcon,
    ApplicationsTab,
    ReviewsTab,
    DocumentsTab,
    AnalyticsTab,
    BatchProcessingTab,
    CreateReviewModal,
    CreateBatchModal
  },
  setup() {
    // Reactive state
    const activeTab = ref('applications')
    const successMessage = ref('')
    const stats = ref({})
    
    // Data arrays
    const applications = ref([])
    const reviews = ref([])
    const documents = ref([])
    const admissions = ref([])
    const pendingVerifications = ref([])
    const analytics = ref([])
    const batches = ref([])
    
    // Loading states
    const loadingApplications = ref(false)
    const loadingReviews = ref(false)
    const loadingDocuments = ref(false)
    const loadingAdmissions = ref(false)
    const loadingVerifications = ref(false)
    const loadingAnalytics = ref(false)
    const loadingBatches = ref(false)
    
    // Modal states
    const showCreateReviewModal = ref(false)
    const showCreateBatchModal = ref(false)
    
    // Editing states
    
    // Submitting states
    const submittingReview = ref(false)
    const submittingBatch = ref(false)
    
    // Form data
    
    const reviewForm = reactive({
      application_id: '',
      academic_score: '',
      interview_score: '',
      overall_score: '',
      recommendation: '',
      comments: '',
      is_final_review: false
    })
    
    const batchForm = reactive({
      name: '',
      description: '',
      batch_type: '',
      application_ids: []
    })
    
    // Filters
    const applicationFilters = reactive({
      search: '',
      status: '',
      university: '',
      program: '',
      intake: '',
      date_from: '',
      date_to: ''
    })
    
    const reviewFilters = reactive({
      search: '',
      reviewer: '',
      recommendation: '',
      date_from: '',
      date_to: ''
    })
    
    const documentFilters = reactive({
      search: '',
      document_type: '',
      is_verified: '',
      application: ''
    })
    
    const analyticsFilters = reactive({
      intake: '',
      program: '',
      date_from: '',
      date_to: ''
    })
    
    const batchFilters = reactive({
      search: '',
      batch_type: '',
      status: '',
      created_by: ''
    })
    
    // Options
    const universities = ref([])
    const programs = ref([])
    const intakes = ref([])
    
    // Errors
    const errors = ref({})
    
    // Tabs configuration
    const tabs = computed(() => [
      { id: 'applications', name: 'Applications', count: applications.value.length },
      { id: 'reviews', name: 'Reviews', count: reviews.value.length },
      { id: 'documents', name: 'Documents', count: documents.value.length },
      { id: 'admissions', name: 'Admissions', count: admissions.value.length },
      { id: 'document-verification', name: 'Document Verification', count: pendingVerifications.value.length },
      { id: 'analytics', name: 'Analytics' },
      { id: 'batch', name: 'Batch Processing', count: batches.value.length }
    ])
    
    // Fetch functions
    const fetchStats = async () => {
      try {
        const response = await api.get('/admissions/dashboard/statistics-simple/')
        stats.value = response.data
      } catch (error) {
        console.error('Error fetching stats:', error)
      }
    }
    
    const fetchApplications = async () => {
      loadingApplications.value = true
      try {
        const params = new URLSearchParams()
        Object.keys(applicationFilters).forEach(key => {
          if (applicationFilters[key]) {
            params.append(key, applicationFilters[key])
          }
        })
        
        const response = await api.get(`/admissions/applications/?${params}`)
        applications.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching applications:', error)
      } finally {
        loadingApplications.value = false
      }
    }
    
    const fetchReviews = async () => {
      loadingReviews.value = true
      try {
        const params = new URLSearchParams()
        Object.keys(reviewFilters).forEach(key => {
          if (reviewFilters[key]) {
            params.append(key, reviewFilters[key])
          }
        })
        
        const response = await api.get(`/admissions/reviews/?${params}`)
        reviews.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching reviews:', error)
      } finally {
        loadingReviews.value = false
      }
    }
    
    const fetchDocuments = async () => {
      loadingDocuments.value = true
      try {
        const params = new URLSearchParams()
        Object.keys(documentFilters).forEach(key => {
          if (documentFilters[key]) {
            params.append(key, documentFilters[key])
          }
        })
        
        const response = await api.get(`/admissions/documents/?${params}`)
        documents.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching documents:', error)
      } finally {
        loadingDocuments.value = false
      }
    }
    
    const fetchAnalytics = async () => {
      loadingAnalytics.value = true
      try {
        const params = new URLSearchParams()
        Object.keys(analyticsFilters).forEach(key => {
          if (analyticsFilters[key]) {
            params.append(key, analyticsFilters[key])
          }
        })
        
        const response = await api.get(`/admissions/analytics/?${params}`)
        analytics.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching analytics:', error)
      } finally {
        loadingAnalytics.value = false
      }
    }
    
    const fetchBatches = async () => {
      loadingBatches.value = true
      try {
        const params = new URLSearchParams()
        Object.keys(batchFilters).forEach(key => {
          if (batchFilters[key]) {
            params.append(key, batchFilters[key])
          }
        })
        
        const response = await api.get(`/admissions/batches/?${params}`)
        batches.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching batches:', error)
      } finally {
        loadingBatches.value = false
      }
    }
    
    const fetchOptions = async () => {
      try {
        const [universitiesRes, programsRes, intakesRes] = await Promise.all([
          api.get('/universities/'),
          api.get('/admissions/programs/'),
          api.get('/admissions/intakes/')
        ])
        
        universities.value = universitiesRes.data.results || universitiesRes.data
        programs.value = programsRes.data.results || programsRes.data
        intakes.value = intakesRes.data.results || intakesRes.data
      } catch (error) {
        console.error('Error fetching options:', error)
      }
    }
    
    // Filter functions
    const applyApplicationFilters = () => {
      fetchApplications()
    }
    
    const clearApplicationFilters = () => {
      Object.keys(applicationFilters).forEach(key => {
        applicationFilters[key] = ''
      })
      fetchApplications()
    }
    
    const applyReviewFilters = () => {
      fetchReviews()
    }
    
    const clearReviewFilters = () => {
      Object.keys(reviewFilters).forEach(key => {
        reviewFilters[key] = ''
      })
      fetchReviews()
    }
    
    const applyDocumentFilters = () => {
      fetchDocuments()
    }
    
    const clearDocumentFilters = () => {
      Object.keys(documentFilters).forEach(key => {
        documentFilters[key] = ''
      })
      fetchDocuments()
    }
    
    const applyAnalyticsFilters = () => {
      fetchAnalytics()
    }
    
    const clearAnalyticsFilters = () => {
      Object.keys(analyticsFilters).forEach(key => {
        analyticsFilters[key] = ''
      })
      fetchAnalytics()
    }
    
    const applyBatchFilters = () => {
      fetchBatches()
    }
    
    const clearBatchFilters = () => {
      Object.keys(batchFilters).forEach(key => {
        batchFilters[key] = ''
      })
      fetchBatches()
    }
    
    // Action functions
    
    const deleteApplication = async (application) => {
      if (confirm('Are you sure you want to delete this application?')) {
        try {
          await api.delete(`/admissions/applications/${application.id}/`)
          successMessage.value = 'Application deleted successfully!'
          setTimeout(() => { successMessage.value = '' }, 3000)
          fetchApplications()
        } catch (error) {
          console.error('Error deleting application:', error)
        }
      }
    }
    
    const submitApplication = async (application) => {
      try {
        await api.post(`/admissions/applications/${application.id}/submit/`)
        successMessage.value = 'Application submitted successfully!'
        setTimeout(() => { successMessage.value = '' }, 3000)
        fetchApplications()
      } catch (error) {
        console.error('Error submitting application:', error)
      }
    }
    
    const approveApplication = async (application) => {
      try {
        await api.post(`/admissions/applications/${application.id}/approve/`)
        successMessage.value = 'Application approved successfully!'
        setTimeout(() => { successMessage.value = '' }, 3000)
        fetchApplications()
      } catch (error) {
        console.error('Error approving application:', error)
      }
    }
    
    const rejectApplication = async (application) => {
      try {
        await api.post(`/admissions/applications/${application.id}/reject/`)
        successMessage.value = 'Application rejected successfully!'
        setTimeout(() => { successMessage.value = '' }, 3000)
        fetchApplications()
      } catch (error) {
        console.error('Error rejecting application:', error)
      }
    }
    
    
    const deleteReview = async (review) => {
      if (confirm('Are you sure you want to delete this review?')) {
        try {
          await api.delete(`/admissions/reviews/${review.id}/`)
          successMessage.value = 'Review deleted successfully!'
          setTimeout(() => { successMessage.value = '' }, 3000)
          fetchReviews()
        } catch (error) {
          console.error('Error deleting review:', error)
        }
      }
    }
    
    const createReview = () => {
      Object.keys(reviewForm).forEach(key => {
        reviewForm[key] = ''
      })
      showCreateReviewModal.value = true
    }
    
    const verifyDocument = async (document) => {
      try {
        await api.post(`/admissions/documents/${document.id}/verify/`)
        successMessage.value = 'Document verified successfully!'
        setTimeout(() => { successMessage.value = '' }, 3000)
        fetchDocuments()
      } catch (error) {
        console.error('Error verifying document:', error)
      }
    }
    
    const downloadDocument = async (document) => {
      try {
        const response = await api.get(`/admissions/documents/${document.id}/download/`, {
          responseType: 'blob'
        })
        
        const url = window.URL.createObjectURL(new Blob([response.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', document.file_name || 'document')
        document.body.appendChild(link)
        link.click()
        link.remove()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('Error downloading document:', error)
      }
    }
    
    const generateReport = async () => {
      try {
        const response = await api.get('/admissions/analytics/generate-report/', {
          responseType: 'blob'
        })
        
        const url = window.URL.createObjectURL(new Blob([response.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', 'application-analytics-report.pdf')
        document.body.appendChild(link)
        link.click()
        link.remove()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('Error generating report:', error)
      }
    }
    
    const createBatch = () => {
      Object.keys(batchForm).forEach(key => {
        batchForm[key] = key === 'application_ids' ? [] : ''
      })
      showCreateBatchModal.value = true
    }
    
    const processBatch = async (batch) => {
      try {
        await api.post(`/admissions/batches/${batch.id}/process/`)
        successMessage.value = 'Batch processing started successfully!'
        setTimeout(() => { successMessage.value = '' }, 3000)
        fetchBatches()
      } catch (error) {
        console.error('Error processing batch:', error)
      }
    }
    
    const deleteBatch = async (batch) => {
      if (confirm('Are you sure you want to delete this batch?')) {
        try {
          await api.delete(`/admissions/batches/${batch.id}/`)
          successMessage.value = 'Batch deleted successfully!'
          setTimeout(() => { successMessage.value = '' }, 3000)
          fetchBatches()
        } catch (error) {
          console.error('Error deleting batch:', error)
        }
      }
    }
    
    // Form submit functions
    
    const handleReviewSubmit = async () => {
      submittingReview.value = true
      Object.keys(errors.value).forEach(key => delete errors.value[key])
      
      try {
        const submitData = { ...reviewForm }
        
        // For creating new reviews, use the add_review action on the application
        if (!submitData.application_id) {
          throw new Error('Application ID is required to create a review')
        }
        
        const response = await api.post(`/admissions/applications/${submitData.application_id}/add_review/`, submitData)
        
        if (response.status === 201) {
          closeReviewModal()
          fetchReviews()
          successMessage.value = 'Review created successfully!'
          setTimeout(() => { successMessage.value = '' }, 3000)
        }
      } catch (error) {
        if (error.response?.data) {
          Object.assign(errors.value, error.response.data)
        }
        console.error('Error submitting review:', error)
      } finally {
        submittingReview.value = false
      }
    }
    
    const handleBatchSubmit = async () => {
      submittingBatch.value = true
      Object.keys(errors.value).forEach(key => delete errors.value[key])
      
      try {
        const submitData = { ...batchForm }
        
        const response = await api.post('/admissions/batches/', submitData)
        
        if (response.status === 201) {
          closeBatchModal()
          fetchBatches()
          successMessage.value = 'Batch created successfully!'
          setTimeout(() => { successMessage.value = '' }, 3000)
        }
      } catch (error) {
        if (error.response?.data) {
          Object.assign(errors.value, error.response.data)
        }
        console.error('Error submitting batch:', error)
      } finally {
        submittingBatch.value = false
      }
    }
    
    // Modal functions
    
    const closeReviewModal = () => {
      showCreateReviewModal.value = false
      Object.keys(reviewForm).forEach(key => {
        reviewForm[key] = ''
      })
      Object.keys(errors.value).forEach(key => delete errors.value[key])
    }
    
    const closeBatchModal = () => {
      showCreateBatchModal.value = false
      Object.keys(batchForm).forEach(key => {
        batchForm[key] = key === 'application_ids' ? [] : ''
      })
      Object.keys(errors.value).forEach(key => delete errors.value[key])
    }
    
    // Sample data for new tabs
    const documentTypes = ref([
      { type: 'transcript', name: 'Academic Transcript', description: 'Official academic records', count: 45 },
      { type: 'certificate', name: 'Certificate', description: 'Educational certificates', count: 32 },
      { type: 'id', name: 'ID Document', description: 'National ID or passport', count: 67 },
      { type: 'photo', name: 'Passport Photo', description: 'Recent passport photo', count: 23 }
    ])

    // Table columns for new tabs
    const admissionColumns = [
      { key: 'student', header: 'Student' },
      { key: 'program', header: 'Program' },
      { key: 'intake', header: 'Intake' },
      { key: 'admission_date', header: 'Admission Date' },
      { key: 'status', header: 'Status' }
    ]

    const verificationColumns = [
      { key: 'student', header: 'Student' },
      { key: 'document_type', header: 'Document Type' },
      { key: 'submission_date', header: 'Submitted' },
      { key: 'status', header: 'Status' },
      { key: 'verifier', header: 'Verifier' }
    ]

    // Actions for new tabs
    const admissionActions = (admission) => `
      <div class="flex space-x-2">
        <button onclick="viewAdmission('${admission.id}')" class="text-primary-600 hover:text-primary-900">View</button>
        <button onclick="editAdmission('${admission.id}')" class="text-indigo-600 hover:text-indigo-900">Edit</button>
        <button onclick="deleteAdmission('${admission.id}')" class="text-red-600 hover:text-red-900">Delete</button>
      </div>
    `

    const verificationActions = (verification) => `
      <div class="flex space-x-2">
        <button onclick="verifyDocument('${verification.id}')" class="text-green-600 hover:text-green-900">Verify</button>
        <button onclick="rejectDocument('${verification.id}')" class="text-red-600 hover:text-red-900">Reject</button>
        <button onclick="viewDocument('${verification.id}')" class="text-primary-600 hover:text-primary-900">View</button>
      </div>
    `

    // New functions for enhanced tabs
    const fetchAdmissions = async () => {
      loadingAdmissions.value = true
      try {
        const response = await api.get('/admissions/intake-admissions/')
        admissions.value = response.data.results || response.data || []
      } catch (error) {
        console.error('Error fetching admissions:', error)
      } finally {
        loadingAdmissions.value = false
      }
    }

    const fetchVerifications = async () => {
      loadingVerifications.value = true
      try {
        const response = await api.get('/admissions/documents/')
        pendingVerifications.value = response.data.results || response.data || []
      } catch (error) {
        console.error('Error fetching verifications:', error)
      } finally {
        loadingVerifications.value = false
      }
    }

    // Export functions
    const exportAdmissions = () => console.log('Exporting admissions...')
    const exportVerifications = () => console.log('Exporting verifications...')

    // Action functions
    const sendAdmissionLetters = () => console.log('Sending admission letters...')
    const processBulkAdmissions = () => console.log('Processing bulk admissions...')
    const generateAdmissionReports = () => console.log('Generating admission reports...')
    const bulkVerifyDocuments = () => console.log('Bulk verifying documents...')

    // Global functions for actions
    window.viewAdmission = (id) => console.log('View admission:', id)
    window.editAdmission = (id) => console.log('Edit admission:', id)
    window.deleteAdmission = (id) => console.log('Delete admission:', id)
    window.verifyDocument = (id) => console.log('Verify document:', id)
    window.rejectDocument = (id) => console.log('Reject document:', id)
    window.viewDocument = (id) => console.log('View document:', id)

    // Utility functions
    const refreshAllData = () => {
      fetchStats()
      fetchApplications()
      fetchReviews()
      fetchDocuments()
      fetchAdmissions()
      fetchVerifications()
      fetchAnalytics()
      fetchBatches()
    }
    
    // Watchers
    watch(activeTab, (newTab) => {
      switch (newTab) {
        case 'applications':
          fetchApplications()
          break
        case 'reviews':
          fetchReviews()
          break
        case 'documents':
          fetchDocuments()
          break
        case 'admissions':
          fetchAdmissions()
          break
        case 'document-verification':
          fetchVerifications()
          break
        case 'analytics':
          fetchAnalytics()
          break
        case 'batch':
          fetchBatches()
          break
      }
    })
    
    // Lifecycle
    onMounted(() => {
      fetchStats()
      fetchOptions()
      fetchApplications()
    })
    
    return {
      // State
      activeTab,
      successMessage,
      stats,
      applications,
      reviews,
      documents,
      admissions,
      pendingVerifications,
      analytics,
      batches,
      loadingApplications,
      loadingReviews,
      loadingDocuments,
      loadingAdmissions,
      loadingVerifications,
      loadingAnalytics,
      loadingBatches,
      showCreateReviewModal,
      showCreateBatchModal,
      submittingReview,
      submittingBatch,
      reviewForm,
      batchForm,
      applicationFilters,
      reviewFilters,
      documentFilters,
      analyticsFilters,
      batchFilters,
      universities,
      programs,
      intakes,
      errors,
      tabs,
      documentTypes,
      admissionColumns,
      verificationColumns,
      admissionActions,
      verificationActions,
      
      // Functions
      fetchStats,
      fetchApplications,
      fetchReviews,
      fetchDocuments,
      fetchAdmissions,
      fetchVerifications,
      fetchAnalytics,
      fetchBatches,
      fetchOptions,
      applyApplicationFilters,
      clearApplicationFilters,
      applyReviewFilters,
      clearReviewFilters,
      applyDocumentFilters,
      clearDocumentFilters,
      applyAnalyticsFilters,
      clearAnalyticsFilters,
      applyBatchFilters,
      clearBatchFilters,
      deleteApplication,
      submitApplication,
      approveApplication,
      rejectApplication,
      deleteReview,
      createReview,
      verifyDocument,
      downloadDocument,
      generateReport,
      createBatch,
      processBatch,
      deleteBatch,
      handleReviewSubmit,
      handleBatchSubmit,
      closeReviewModal,
      closeBatchModal,
      refreshAllData,
      exportAdmissions,
      exportVerifications,
      sendAdmissionLetters,
      processBulkAdmissions,
      generateAdmissionReports,
      bulkVerifyDocuments
    }
  }
}
</script>