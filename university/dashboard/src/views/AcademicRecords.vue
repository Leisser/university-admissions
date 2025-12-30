<template>
  <div class="p-6">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Academic Records Management</h1>
        <p class="text-gray-600">
          Manage academic records, document verification, and qualification checking
        </p>
      </div>
      <div class="flex items-center space-x-3">
        <button
          @click="refreshAllData"
          class="flex items-center px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
        >
          <ArrowPathIcon class="w-4 h-4 mr-2" />
          Refresh
        </button>
        <button
          @click="showCreateRecordModal = true"
          class="flex items-center px-4 py-2 text-sm font-medium text-white bg-primary-600 border border-transparent rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
        >
          <PlusIcon class="w-4 h-4 mr-2" />
          New Record
        </button>
      </div>
    </div>

    <!-- Success Message -->
    <div v-if="successMessage" class="mb-4 p-4 bg-green-50 border border-green-200 rounded-md">
      <div class="flex">
        <div class="flex-shrink-0">
          <CheckCircleIcon class="w-5 h-5 text-green-400" />
        </div>
        <div class="ml-3">
          <p class="text-sm font-medium text-green-800">{{ successMessage }}</p>
        </div>
      </div>
    </div>

    <!-- Stats Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="p-5">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <BookOpenIcon class="h-6 w-6 text-blue-600" />
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Total Records</dt>
                <dd class="text-lg font-medium text-gray-900">{{ stats.total_records || 0 }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="p-5">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <CheckCircleIcon class="h-6 w-6 text-green-600" />
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Verified</dt>
                <dd class="text-lg font-medium text-gray-900">{{ stats.verified || 0 }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="p-5">
          <div class="flex-shrink-0">
            <ClockIcon class="h-6 w-6 text-yellow-600" />
          </div>
          <div class="ml-5 w-0 flex-1">
            <dl>
              <dt class="text-sm font-medium text-gray-500 truncate">Pending Verification</dt>
              <dd class="text-lg font-medium text-gray-900">
                {{ stats.pending_verification || 0 }}
              </dd>
            </dl>
          </div>
        </div>
      </div>

      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="p-5">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <ExclamationTriangleIcon class="h-6 w-6 text-red-600" />
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Discrepancies</dt>
                <dd class="text-lg font-medium text-gray-900">{{ stats.discrepancies || 0 }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Tabs -->
    <div class="bg-white shadow rounded-lg">
      <div class="border-b border-gray-200">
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
            <span
              v-if="tab.count !== undefined"
              class="ml-2 bg-gray-100 text-gray-900 py-0.5 px-2.5 rounded-full text-xs"
            >
              {{ tab.count }}
            </span>
          </button>
        </nav>
      </div>

      <!-- Tab Content -->
      <div class="p-6">
        <!-- Academic Records Tab -->
        <div v-if="activeTab === 'academic_records'">
          <AcademicRecordsTab
            :records="academicRecords"
            :loading="loadingAcademicRecords"
            :filters="academicRecordFilters"
            @apply-filters="applyAcademicRecordFilters"
            @clear-filters="clearAcademicRecordFilters"
            @edit="editAcademicRecord"
            @delete="deleteAcademicRecord"
            @verify="verifyAcademicRecord"
          />
        </div>

        <!-- Document Verification Tab -->
        <div v-if="activeTab === 'document_verification'">
          <DocumentVerificationTab
            :records="academicRecords"
            :loading="loadingAcademicRecords"
            :filters="documentVerificationFilters"
            @apply-filters="applyDocumentVerificationFilters"
            @clear-filters="clearDocumentVerificationFilters"
            @verify="verifyDocument"
            @reject="rejectDocument"
            @request-clarification="requestClarification"
          />
        </div>

        <!-- Qualification Checking Tab -->
        <div v-if="activeTab === 'qualification_checking'">
          <QualificationCheckingTab
            :records="academicRecords"
            :loading="loadingAcademicRecords"
            :filters="qualificationCheckingFilters"
            @apply-filters="applyQualificationCheckingFilters"
            @clear-filters="clearQualificationCheckingFilters"
            @check-qualifications="checkQualifications"
            @auto-verify="autoVerifyQualifications"
          />
        </div>
      </div>
    </div>

    <!-- Create Academic Record Modal -->
    <CreateAcademicRecordModal
      v-if="showCreateRecordModal"
      :show="showCreateRecordModal"
      :editing="editingRecord"
      :form-data="recordForm"
      :errors="errors"
      :submitting="submittingRecord"
      :users="users"
      @close="closeRecordModal"
      @submit="handleRecordSubmit"
    />
  </div>
</template>

<script>
import { ref, reactive, onMounted, watch, computed } from 'vue'
import {
  ArrowPathIcon,
  PlusIcon,
  CheckCircleIcon,
  BookOpenIcon,
  ClockIcon,
  ExclamationTriangleIcon
} from '@heroicons/vue/24/outline'
import api from '@/services/api'
import AcademicRecordsTab from '@/components/academic-records/AcademicRecordsTab.vue'
import DocumentVerificationTab from '@/components/academic-records/DocumentVerificationTab.vue'
import QualificationCheckingTab from '@/components/academic-records/QualificationCheckingTab.vue'
import CreateAcademicRecordModal from '@/components/academic-records/CreateAcademicRecordModal.vue'

export default {
  name: 'AcademicRecords',
  components: {
    ArrowPathIcon,
    PlusIcon,
    CheckCircleIcon,
    BookOpenIcon,
    ClockIcon,
    ExclamationTriangleIcon,
    AcademicRecordsTab,
    DocumentVerificationTab,
    QualificationCheckingTab,
    CreateAcademicRecordModal
  },
  setup() {
    // Reactive state
    const activeTab = ref('academic_records')
    const successMessage = ref('')
    const stats = ref({})

    // Data arrays
    const academicRecords = ref([])

    // Loading states
    const loadingAcademicRecords = ref(false)

    // Modal states
    const showCreateRecordModal = ref(false)

    // Editing states
    const editingRecord = ref(null)

    // Submitting states
    const submittingRecord = ref(false)

    // Form data
    const recordForm = reactive({
      user_id: '',
      institution_name: '',
      qualification_type: '',
      field_of_study: '',
      year_of_completion: '',
      gpa: '',
      grade_classification: '',
      transcript_file: null,
      certificate_file: null,
      is_verified: false,
      verification_notes: '',
      verified_by: '',
      verified_at: ''
    })

    // Filters
    const academicRecordFilters = reactive({
      search: '',
      institution: '',
      qualification_type: '',
      year_from: '',
      year_to: '',
      is_verified: ''
    })

    const documentVerificationFilters = reactive({
      search: '',
      verification_status: '',
      institution: '',
      date_from: '',
      date_to: ''
    })

    const qualificationCheckingFilters = reactive({
      search: '',
      qualification_type: '',
      institution: '',
      gpa_min: '',
      gpa_max: ''
    })

    // Options
    const users = ref([])

    // Errors
    const errors = ref({})

    // Tabs configuration
    const tabs = computed(() => [
      { id: 'academic_records', name: 'Academic Records', count: academicRecords.value.length },
      { id: 'document_verification', name: 'Document Verification' },
      { id: 'qualification_checking', name: 'Qualification Checking' }
    ])

    // Fetch functions
    const fetchStats = async () => {
      try {
        const response = await api.get('/admissions/academic-record-stats/')
        stats.value = response.data
      } catch (error) {
        console.error('Error fetching stats:', error)
      }
    }

    const fetchAcademicRecords = async () => {
      loadingAcademicRecords.value = true
      try {
        const params = new URLSearchParams()
        Object.keys(academicRecordFilters).forEach(key => {
          if (academicRecordFilters[key]) {
            params.append(key, academicRecordFilters[key])
          }
        })

        const response = await api.get(`/admissions/academic-records/?${params}`)
        academicRecords.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching academic records:', error)
      } finally {
        loadingAcademicRecords.value = false
      }
    }

    const fetchOptions = async () => {
      try {
        const usersRes = await api.get('/core/users/')
        users.value = usersRes.data.results || usersRes.data
      } catch (error) {
        console.error('Error fetching options:', error)
      }
    }

    // Filter functions
    const applyAcademicRecordFilters = () => {
      fetchAcademicRecords()
    }

    const clearAcademicRecordFilters = () => {
      Object.keys(academicRecordFilters).forEach(key => {
        academicRecordFilters[key] = ''
      })
      fetchAcademicRecords()
    }

    const applyDocumentVerificationFilters = () => {
      fetchAcademicRecords()
    }

    const clearDocumentVerificationFilters = () => {
      Object.keys(documentVerificationFilters).forEach(key => {
        documentVerificationFilters[key] = ''
      })
      fetchAcademicRecords()
    }

    const applyQualificationCheckingFilters = () => {
      fetchAcademicRecords()
    }

    const clearQualificationCheckingFilters = () => {
      Object.keys(qualificationCheckingFilters).forEach(key => {
        qualificationCheckingFilters[key] = ''
      })
      fetchAcademicRecords()
    }

    // Action functions
    const editAcademicRecord = record => {
      editingRecord.value = record
      Object.keys(recordForm).forEach(key => {
        if (record[key] !== undefined) {
          recordForm[key] = record[key]
        }
      })
      showCreateRecordModal.value = true
    }

    const deleteAcademicRecord = async record => {
      if (confirm('Are you sure you want to delete this academic record?')) {
        try {
          await api.delete(`/admissions/academic-records/${record.id}/`)
          successMessage.value = 'Academic record deleted successfully!'
          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
          fetchAcademicRecords()
        } catch (error) {
          console.error('Error deleting academic record:', error)
        }
      }
    }

    const verifyAcademicRecord = async record => {
      try {
        await api.post(`/admissions/academic-records/${record.id}/verify/`)
        successMessage.value = 'Academic record verified successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
        fetchAcademicRecords()
      } catch (error) {
        console.error('Error verifying academic record:', error)
      }
    }

    const verifyDocument = async (record, verificationData) => {
      try {
        await api.post(
          `/admissions/academic-records/${record.id}/verify-document/`,
          verificationData
        )
        successMessage.value = 'Document verified successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
        fetchAcademicRecords()
      } catch (error) {
        console.error('Error verifying document:', error)
      }
    }

    const rejectDocument = async (record, rejectionData) => {
      try {
        await api.post(`/admissions/academic-records/${record.id}/reject-document/`, rejectionData)
        successMessage.value = 'Document rejected successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
        fetchAcademicRecords()
      } catch (error) {
        console.error('Error rejecting document:', error)
      }
    }

    const requestClarification = async (record, clarificationData) => {
      try {
        await api.post(
          `/admissions/academic-records/${record.id}/request-clarification/`,
          clarificationData
        )
        successMessage.value = 'Clarification requested successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
        fetchAcademicRecords()
      } catch (error) {
        console.error('Error requesting clarification:', error)
      }
    }

    const checkQualifications = async record => {
      try {
        const response = await api.post(
          `/admissions/academic-records/${record.id}/check-qualifications/`
        )
        successMessage.value = 'Qualification check completed successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
        fetchAcademicRecords()
        return response.data
      } catch (error) {
        console.error('Error checking qualifications:', error)
      }
    }

    const autoVerifyQualifications = async record => {
      try {
        await api.post(`/admissions/academic-records/${record.id}/auto-verify/`)
        successMessage.value = 'Qualifications auto-verified successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
        fetchAcademicRecords()
      } catch (error) {
        console.error('Error auto-verifying qualifications:', error)
      }
    }

    // Form submit functions
    const handleRecordSubmit = async () => {
      submittingRecord.value = true
      Object.keys(errors.value).forEach(key => delete errors.value[key])

      try {
        const submitData = { ...recordForm }

        const url = editingRecord.value
          ? `/admissions/academic-records/${editingRecord.value.id}/`
          : '/admissions/academic-records/'
        const method = editingRecord.value ? 'PUT' : 'POST'

        const response = await api({
          method,
          url,
          data: submitData
        })

        if (response.status === 200 || response.status === 201) {
          closeRecordModal()
          fetchAcademicRecords()
          successMessage.value = `Academic record ${editingRecord.value ? 'updated' : 'created'} successfully!`
          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
        }
      } catch (error) {
        if (error.response?.data) {
          Object.assign(errors.value, error.response.data)
        }
        console.error('Error submitting academic record:', error)
      } finally {
        submittingRecord.value = false
      }
    }

    // Modal functions
    const closeRecordModal = () => {
      showCreateRecordModal.value = false
      editingRecord.value = null
      Object.keys(recordForm).forEach(key => {
        recordForm[key] = ''
      })
      Object.keys(errors.value).forEach(key => delete errors.value[key])
    }

    // Utility functions
    const refreshAllData = () => {
      fetchStats()
      fetchAcademicRecords()
    }

    // Watchers
    watch(activeTab, newTab => {
      if (newTab === 'academic_records') {
        fetchAcademicRecords()
      }
    })

    // Lifecycle
    onMounted(() => {
      fetchStats()
      fetchOptions()
      fetchAcademicRecords()
    })

    return {
      // State
      activeTab,
      successMessage,
      stats,
      academicRecords,
      loadingAcademicRecords,
      showCreateRecordModal,
      editingRecord,
      submittingRecord,
      recordForm,
      academicRecordFilters,
      documentVerificationFilters,
      qualificationCheckingFilters,
      users,
      errors,
      tabs,

      // Functions
      fetchStats,
      fetchAcademicRecords,
      fetchOptions,
      applyAcademicRecordFilters,
      clearAcademicRecordFilters,
      applyDocumentVerificationFilters,
      clearDocumentVerificationFilters,
      applyQualificationCheckingFilters,
      clearQualificationCheckingFilters,
      editAcademicRecord,
      deleteAcademicRecord,
      verifyAcademicRecord,
      verifyDocument,
      rejectDocument,
      requestClarification,
      checkQualifications,
      autoVerifyQualifications,
      handleRecordSubmit,
      closeRecordModal,
      refreshAllData
    }
  }
}
</script>
