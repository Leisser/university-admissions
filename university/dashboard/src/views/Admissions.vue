<template>
  <div class="p-6">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Admission Management</h1>
        <p class="text-gray-600">
          Manage intake admissions, status tracking, confirmation fees, and admission letters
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
          @click="showCreateAdmissionModal = true"
          class="flex items-center px-4 py-2 text-sm font-medium text-white bg-primary-600 border border-transparent rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
        >
          <PlusIcon class="w-4 h-4 mr-2" />
          New Admission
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
              <AcademicCapIcon class="h-6 w-6 text-blue-600" />
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Total Admissions</dt>
                <dd class="text-lg font-medium text-gray-900">{{ stats.total_admissions || 0 }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="p-5">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <ClockIcon class="h-6 w-6 text-yellow-600" />
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Pending</dt>
                <dd class="text-lg font-medium text-gray-900">{{ stats.pending || 0 }}</dd>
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
                <dt class="text-sm font-medium text-gray-500 truncate">Confirmed</dt>
                <dd class="text-lg font-medium text-gray-900">{{ stats.confirmed || 0 }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="p-5">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <CurrencyDollarIcon class="h-6 w-6 text-purple-600" />
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Fees Collected</dt>
                <dd class="text-lg font-medium text-gray-900">
                  UGX {{ formatCurrency(stats.fees_collected || 0) }}
                </dd>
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
        <!-- Intake Admissions Tab -->
        <div v-if="activeTab === 'intake_admissions'">
          <IntakeAdmissionsTab
            :admissions="intakeAdmissions"
            :loading="loadingIntakeAdmissions"
            :filters="intakeAdmissionFilters"
            @apply-filters="applyIntakeAdmissionFilters"
            @clear-filters="clearIntakeAdmissionFilters"
            @edit="editIntakeAdmission"
            @delete="deleteIntakeAdmission"
            @confirm="confirmAdmission"
            @enroll="enrollStudent"
          />
        </div>

        <!-- Status Tracking Tab -->
        <div v-if="activeTab === 'status_tracking'">
          <StatusTrackingTab
            :admissions="intakeAdmissions"
            :loading="loadingIntakeAdmissions"
            :filters="statusTrackingFilters"
            @apply-filters="applyStatusTrackingFilters"
            @clear-filters="clearStatusTrackingFilters"
            @update-status="updateAdmissionStatus"
          />
        </div>

        <!-- Confirmation Fees Tab -->
        <div v-if="activeTab === 'confirmation_fees'">
          <ConfirmationFeesTab
            :admissions="intakeAdmissions"
            :loading="loadingIntakeAdmissions"
            :filters="confirmationFeeFilters"
            @apply-filters="applyConfirmationFeeFilters"
            @clear-filters="clearConfirmationFeeFilters"
            @process-payment="processConfirmationPayment"
            @generate-invoice="generateConfirmationInvoice"
          />
        </div>

        <!-- Admission Letters Tab -->
        <div v-if="activeTab === 'admission_letters'">
          <AdmissionLettersTab
            :admissions="intakeAdmissions"
            :loading="loadingIntakeAdmissions"
            :filters="admissionLetterFilters"
            @apply-filters="applyAdmissionLetterFilters"
            @clear-filters="clearAdmissionLetterFilters"
            @generate-letter="generateAdmissionLetter"
            @send-letter="sendAdmissionLetter"
          />
        </div>
      </div>
    </div>

    <!-- Create Admission Modal -->
    <CreateAdmissionModal
      v-if="showCreateAdmissionModal"
      :show="showCreateAdmissionModal"
      :editing="editingAdmission"
      :form-data="admissionForm"
      :errors="errors"
      :submitting="submittingAdmission"
      :program-intakes="programIntakes"
      :applications="applications"
      @close="closeAdmissionModal"
      @submit="handleAdmissionSubmit"
    />
  </div>
</template>

<script>
import { ref, reactive, onMounted, watch, computed } from 'vue'
import {
  ArrowPathIcon,
  PlusIcon,
  CheckCircleIcon,
  AcademicCapIcon,
  ClockIcon,
  CurrencyDollarIcon
} from '@heroicons/vue/24/outline'
import api from '@/services/api'
import IntakeAdmissionsTab from '@/components/admissions/IntakeAdmissionsTab.vue'
import StatusTrackingTab from '@/components/admissions/StatusTrackingTab.vue'
import ConfirmationFeesTab from '@/components/admissions/ConfirmationFeesTab.vue'
import AdmissionLettersTab from '@/components/admissions/AdmissionLettersTab.vue'
import CreateAdmissionModal from '@/components/admissions/CreateAdmissionModal.vue'

export default {
  name: 'Admissions',
  components: {
    ArrowPathIcon,
    PlusIcon,
    CheckCircleIcon,
    AcademicCapIcon,
    ClockIcon,
    CurrencyDollarIcon,
    IntakeAdmissionsTab,
    StatusTrackingTab,
    ConfirmationFeesTab,
    AdmissionLettersTab,
    CreateAdmissionModal
  },
  setup() {
    // Reactive state
    const activeTab = ref('intake_admissions')
    const successMessage = ref('')
    const stats = ref({})

    // Data arrays
    const intakeAdmissions = ref([])

    // Loading states
    const loadingIntakeAdmissions = ref(false)

    // Modal states
    const showCreateAdmissionModal = ref(false)

    // Editing states
    const editingAdmission = ref(null)

    // Submitting states
    const submittingAdmission = ref(false)

    // Form data
    const admissionForm = reactive({
      program_intake_id: '',
      application_id: '',
      user_id: '',
      student_id: '',
      admission_status: 'pending',
      admission_date: '',
      confirmation_date: '',
      enrollment_date: '',
      confirmation_fee_amount: 50000.0,
      confirmation_fee_paid: false,
      confirmation_fee_payment_date: '',
      confirmation_fee_payment_method: '',
      confirmation_fee_reference: '',
      notes: ''
    })

    // Filters
    const intakeAdmissionFilters = reactive({
      search: '',
      status: '',
      program_intake: '',
      date_from: '',
      date_to: ''
    })

    const statusTrackingFilters = reactive({
      search: '',
      status: '',
      program_intake: '',
      date_from: '',
      date_to: ''
    })

    const confirmationFeeFilters = reactive({
      search: '',
      payment_status: '',
      program_intake: '',
      date_from: '',
      date_to: ''
    })

    const admissionLetterFilters = reactive({
      search: '',
      letter_status: '',
      program_intake: '',
      date_from: '',
      date_to: ''
    })

    // Options
    const programIntakes = ref([])
    const applications = ref([])

    // Errors
    const errors = ref({})

    // Tabs configuration
    const tabs = computed(() => [
      { id: 'intake_admissions', name: 'Intake Admissions', count: intakeAdmissions.value.length },
      { id: 'status_tracking', name: 'Status Tracking' },
      { id: 'confirmation_fees', name: 'Confirmation Fees' },
      { id: 'admission_letters', name: 'Admission Letters' }
    ])

    // Fetch functions
    const fetchStats = async () => {
      try {
        const response = await api.get('/admissions/intake-admission-stats/')
        stats.value = response.data
      } catch (error) {
        console.error('Error fetching stats:', error)
      }
    }

    const fetchIntakeAdmissions = async () => {
      loadingIntakeAdmissions.value = true
      try {
        const params = new URLSearchParams()
        Object.keys(intakeAdmissionFilters).forEach(key => {
          if (intakeAdmissionFilters[key]) {
            params.append(key, intakeAdmissionFilters[key])
          }
        })

        const response = await api.get(`/admissions/intake-admissions/?${params}`)
        intakeAdmissions.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching intake admissions:', error)
      } finally {
        loadingIntakeAdmissions.value = false
      }
    }

    const fetchOptions = async () => {
      try {
        const [programIntakesRes, applicationsRes] = await Promise.all([
          api.get('/admissions/program-intakes/'),
          api.get('/admissions/applications/')
        ])

        programIntakes.value = programIntakesRes.data.results || programIntakesRes.data
        applications.value = applicationsRes.data.results || applicationsRes.data
      } catch (error) {
        console.error('Error fetching options:', error)
      }
    }

    // Filter functions
    const applyIntakeAdmissionFilters = () => {
      fetchIntakeAdmissions()
    }

    const clearIntakeAdmissionFilters = () => {
      Object.keys(intakeAdmissionFilters).forEach(key => {
        intakeAdmissionFilters[key] = ''
      })
      fetchIntakeAdmissions()
    }

    const applyStatusTrackingFilters = () => {
      fetchIntakeAdmissions()
    }

    const clearStatusTrackingFilters = () => {
      Object.keys(statusTrackingFilters).forEach(key => {
        statusTrackingFilters[key] = ''
      })
      fetchIntakeAdmissions()
    }

    const applyConfirmationFeeFilters = () => {
      fetchIntakeAdmissions()
    }

    const clearConfirmationFeeFilters = () => {
      Object.keys(confirmationFeeFilters).forEach(key => {
        confirmationFeeFilters[key] = ''
      })
      fetchIntakeAdmissions()
    }

    const applyAdmissionLetterFilters = () => {
      fetchIntakeAdmissions()
    }

    const clearAdmissionLetterFilters = () => {
      Object.keys(admissionLetterFilters).forEach(key => {
        admissionLetterFilters[key] = ''
      })
      fetchIntakeAdmissions()
    }

    // Action functions
    const editIntakeAdmission = admission => {
      editingAdmission.value = admission
      Object.keys(admissionForm).forEach(key => {
        if (admission[key] !== undefined) {
          admissionForm[key] = admission[key]
        }
      })
      showCreateAdmissionModal.value = true
    }

    const deleteIntakeAdmission = async admission => {
      if (confirm('Are you sure you want to delete this admission?')) {
        try {
          await api.delete(`/admissions/intake-admissions/${admission.id}/`)
          successMessage.value = 'Admission deleted successfully!'
          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
          fetchIntakeAdmissions()
        } catch (error) {
          console.error('Error deleting admission:', error)
        }
      }
    }

    const confirmAdmission = async admission => {
      try {
        await api.post(`/admissions/intake-admissions/${admission.id}/confirm/`)
        successMessage.value = 'Admission confirmed successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
        fetchIntakeAdmissions()
      } catch (error) {
        console.error('Error confirming admission:', error)
      }
    }

    const enrollStudent = async admission => {
      try {
        await api.post(`/admissions/intake-admissions/${admission.id}/enroll/`)
        successMessage.value = 'Student enrolled successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
        fetchIntakeAdmissions()
      } catch (error) {
        console.error('Error enrolling student:', error)
      }
    }

    const updateAdmissionStatus = async (admission, newStatus) => {
      try {
        await api.patch(`/admissions/intake-admissions/${admission.id}/`, {
          admission_status: newStatus
        })
        successMessage.value = 'Admission status updated successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
        fetchIntakeAdmissions()
      } catch (error) {
        console.error('Error updating admission status:', error)
      }
    }

    const processConfirmationPayment = async (admission, paymentData) => {
      try {
        await api.post(
          `/admissions/intake-admissions/${admission.id}/process-payment/`,
          paymentData
        )
        successMessage.value = 'Confirmation payment processed successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
        fetchIntakeAdmissions()
      } catch (error) {
        console.error('Error processing confirmation payment:', error)
      }
    }

    const generateConfirmationInvoice = async admission => {
      try {
        const response = await api.get(
          `/admissions/intake-admissions/${admission.id}/generate-invoice/`,
          {
            responseType: 'blob'
          }
        )

        const url = window.URL.createObjectURL(new Blob([response.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', `confirmation-invoice-${admission.uni_id}.pdf`)
        document.body.appendChild(link)
        link.click()
        link.remove()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('Error generating confirmation invoice:', error)
      }
    }

    const generateAdmissionLetter = async admission => {
      try {
        const response = await api.get(
          `/admissions/intake-admissions/${admission.id}/generate-letter/`,
          {
            responseType: 'blob'
          }
        )

        const url = window.URL.createObjectURL(new Blob([response.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', `admission-letter-${admission.uni_id}.pdf`)
        document.body.appendChild(link)
        link.click()
        link.remove()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('Error generating admission letter:', error)
      }
    }

    const sendAdmissionLetter = async admission => {
      try {
        await api.post(`/admissions/intake-admissions/${admission.id}/send-letter/`)
        successMessage.value = 'Admission letter sent successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
        fetchIntakeAdmissions()
      } catch (error) {
        console.error('Error sending admission letter:', error)
      }
    }

    // Form submit functions
    const handleAdmissionSubmit = async () => {
      submittingAdmission.value = true
      Object.keys(errors.value).forEach(key => delete errors.value[key])

      try {
        const submitData = { ...admissionForm }

        const url = editingAdmission.value
          ? `/admissions/intake-admissions/${editingAdmission.value.id}/`
          : '/admissions/intake-admissions/'
        const method = editingAdmission.value ? 'PUT' : 'POST'

        const response = await api({
          method,
          url,
          data: submitData
        })

        if (response.status === 200 || response.status === 201) {
          closeAdmissionModal()
          fetchIntakeAdmissions()
          successMessage.value = `Admission ${editingAdmission.value ? 'updated' : 'created'} successfully!`
          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
        }
      } catch (error) {
        if (error.response?.data) {
          Object.assign(errors.value, error.response.data)
        }
        console.error('Error submitting admission:', error)
      } finally {
        submittingAdmission.value = false
      }
    }

    // Modal functions
    const closeAdmissionModal = () => {
      showCreateAdmissionModal.value = false
      editingAdmission.value = null
      Object.keys(admissionForm).forEach(key => {
        admissionForm[key] = ''
      })
      Object.keys(errors.value).forEach(key => delete errors.value[key])
    }

    // Utility functions
    const refreshAllData = () => {
      fetchStats()
      fetchIntakeAdmissions()
    }

    const formatCurrency = amount => {
      return new Intl.NumberFormat('en-UG').format(amount)
    }

    // Watchers
    watch(activeTab, newTab => {
      if (newTab === 'intake_admissions') {
        fetchIntakeAdmissions()
      }
    })

    // Lifecycle
    onMounted(() => {
      fetchStats()
      fetchOptions()
      fetchIntakeAdmissions()
    })

    return {
      // State
      activeTab,
      successMessage,
      stats,
      intakeAdmissions,
      loadingIntakeAdmissions,
      showCreateAdmissionModal,
      editingAdmission,
      submittingAdmission,
      admissionForm,
      intakeAdmissionFilters,
      statusTrackingFilters,
      confirmationFeeFilters,
      admissionLetterFilters,
      programIntakes,
      applications,
      errors,
      tabs,

      // Functions
      fetchStats,
      fetchIntakeAdmissions,
      fetchOptions,
      applyIntakeAdmissionFilters,
      clearIntakeAdmissionFilters,
      applyStatusTrackingFilters,
      clearStatusTrackingFilters,
      applyConfirmationFeeFilters,
      clearConfirmationFeeFilters,
      applyAdmissionLetterFilters,
      clearAdmissionLetterFilters,
      editIntakeAdmission,
      deleteIntakeAdmission,
      confirmAdmission,
      enrollStudent,
      updateAdmissionStatus,
      processConfirmationPayment,
      generateConfirmationInvoice,
      generateAdmissionLetter,
      sendAdmissionLetter,
      handleAdmissionSubmit,
      closeAdmissionModal,
      refreshAllData,
      formatCurrency
    }
  }
}
</script>
