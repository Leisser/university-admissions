<template>
  <div class="p-6">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Scholarships & Financial Aid</h1>
        <p class="text-gray-600">
          Manage scholarships, financial aid applications, and fee structures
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
          @click="showCreateScholarshipModal = true"
          class="flex items-center px-4 py-2 text-sm font-medium text-white bg-primary-600 border border-transparent rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
        >
          <PlusIcon class="w-4 h-4 mr-2" />
          New Scholarship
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
              <CurrencyDollarIcon class="h-6 w-6 text-green-600" />
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Total Scholarships</dt>
                <dd class="text-lg font-medium text-gray-900">
                  {{ stats.total_scholarships || 0 }}
                </dd>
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
                <dt class="text-sm font-medium text-gray-500 truncate">Pending Applications</dt>
                <dd class="text-lg font-medium text-gray-900">
                  {{ stats.pending_applications || 0 }}
                </dd>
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
                <dt class="text-sm font-medium text-gray-500 truncate">Approved</dt>
                <dd class="text-lg font-medium text-gray-900">{{ stats.approved || 0 }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="p-5">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <BanknotesIcon class="h-6 w-6 text-blue-600" />
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Total Aid Amount</dt>
                <dd class="text-lg font-medium text-gray-900">
                  UGX {{ formatCurrency(stats.total_aid_amount || 0) }}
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
        <!-- Scholarships Tab -->
        <div v-if="activeTab === 'scholarships'">
          <div class="text-center py-12">
            <CurrencyDollarIcon class="mx-auto h-12 w-12 text-gray-400" />
            <h3 class="mt-2 text-sm font-medium text-gray-900">Scholarships Management</h3>
            <p class="mt-1 text-sm text-gray-500">Scholarship management interface coming soon.</p>
          </div>
        </div>

        <!-- Financial Aid Tab -->
        <div v-if="activeTab === 'financial_aid'">
          <div class="text-center py-12">
            <BanknotesIcon class="mx-auto h-12 w-12 text-gray-400" />
            <h3 class="mt-2 text-sm font-medium text-gray-900">Financial Aid Management</h3>
            <p class="mt-1 text-sm text-gray-500">
              Financial aid management interface coming soon.
            </p>
          </div>
        </div>

        <!-- Fee Structures Tab -->
        <div v-if="activeTab === 'fee_structures'">
          <div class="text-center py-12">
            <DocumentTextIcon class="mx-auto h-12 w-12 text-gray-400" />
            <h3 class="mt-2 text-sm font-medium text-gray-900">Fee Structures</h3>
            <p class="mt-1 text-sm text-gray-500">
              Fee structure management interface coming soon.
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, onMounted, computed } from 'vue'
import {
  ArrowPathIcon,
  PlusIcon,
  CheckCircleIcon,
  CurrencyDollarIcon,
  ClockIcon,
  BanknotesIcon,
  DocumentTextIcon
} from '@heroicons/vue/24/outline'
import api from '@/services/api'

export default {
  name: 'Scholarships',
  components: {
    ArrowPathIcon,
    PlusIcon,
    CheckCircleIcon,
    CurrencyDollarIcon,
    ClockIcon,
    BanknotesIcon,
    DocumentTextIcon
  },
  setup() {
    // Reactive state
    const activeTab = ref('scholarships')
    const successMessage = ref('')
    const stats = ref({})

    // Modal states
    const showCreateScholarshipModal = ref(false)

    // Tabs configuration
    const tabs = computed(() => [
      { id: 'scholarships', name: 'Scholarships' },
      { id: 'financial_aid', name: 'Financial Aid' },
      { id: 'fee_structures', name: 'Fee Structures' }
    ])

    // Fetch functions
    const fetchStats = async () => {
      try {
        // Mock stats for now
        stats.value = {
          total_scholarships: 0,
          pending_applications: 0,
          approved: 0,
          total_aid_amount: 0
        }
      } catch (error) {
        console.error('Error fetching stats:', error)
      }
    }

    // Utility functions
    const refreshAllData = () => {
      fetchStats()
    }

    const formatCurrency = amount => {
      return new Intl.NumberFormat('en-UG').format(amount)
    }

    // Lifecycle
    onMounted(() => {
      fetchStats()
    })

    return {
      // State
      activeTab,
      successMessage,
      stats,
      showCreateScholarshipModal,
      tabs,

      // Functions
      fetchStats,
      refreshAllData,
      formatCurrency
    }
  }
}
</script>
