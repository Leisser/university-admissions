<template>
  <div class="p-6">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Analytics & Reports</h1>
        <p class="text-gray-600">Application analytics, conversion tracking, and performance metrics</p>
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
          @click="generateReport"
          class="flex items-center px-4 py-2 text-sm font-medium text-white bg-primary-600 border border-transparent rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
        >
          <DocumentArrowDownIcon class="w-4 h-4 mr-2" />
          Generate Report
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
              <ChartBarIcon class="h-6 w-6 text-blue-600" />
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Total Applications</dt>
                <dd class="text-lg font-medium text-gray-900">{{ stats.total_applications || 0 }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="p-5">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <ArrowTrendingUpIcon class="h-6 w-6 text-green-600" />
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Conversion Rate</dt>
                <dd class="text-lg font-medium text-gray-900">{{ stats.conversion_rate || 0 }}%</dd>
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
                <dt class="text-sm font-medium text-gray-500 truncate">Avg Processing Time</dt>
                <dd class="text-lg font-medium text-gray-900">{{ stats.avg_processing_time || 0 }} days</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="p-5">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <UsersIcon class="h-6 w-6 text-purple-600" />
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Enrolled Students</dt>
                <dd class="text-lg font-medium text-gray-900">{{ stats.enrolled_students || 0 }}</dd>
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
          </button>
        </nav>
      </div>

      <!-- Tab Content -->
      <div class="p-6">
        <!-- Application Analytics Tab -->
        <div v-if="activeTab === 'application_analytics'">
          <div class="text-center py-12">
            <ChartBarIcon class="mx-auto h-12 w-12 text-gray-400" />
            <h3 class="mt-2 text-sm font-medium text-gray-900">Application Analytics</h3>
            <p class="mt-1 text-sm text-gray-500">Application analytics dashboard coming soon.</p>
          </div>
        </div>

        <!-- Conversion Tracking Tab -->
        <div v-if="activeTab === 'conversion_tracking'">
          <div class="text-center py-12">
            <ArrowTrendingUpIcon class="mx-auto h-12 w-12 text-gray-400" />
            <h3 class="mt-2 text-sm font-medium text-gray-900">Conversion Tracking</h3>
            <p class="mt-1 text-sm text-gray-500">Conversion tracking interface coming soon.</p>
          </div>
        </div>

        <!-- Performance Metrics Tab -->
        <div v-if="activeTab === 'performance_metrics'">
          <div class="text-center py-12">
            <ChartPieIcon class="mx-auto h-12 w-12 text-gray-400" />
            <h3 class="mt-2 text-sm font-medium text-gray-900">Performance Metrics</h3>
            <p class="mt-1 text-sm text-gray-500">Performance metrics dashboard coming soon.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { ArrowPathIcon, DocumentArrowDownIcon, CheckCircleIcon, ChartBarIcon, ArrowTrendingUpIcon, ClockIcon, UsersIcon, ChartPieIcon } from '@heroicons/vue/24/outline'
import api from '@/services/api'

export default {
  name: 'Analytics',
  components: {
    ArrowPathIcon,
    DocumentArrowDownIcon,
    CheckCircleIcon,
    ChartBarIcon,
    ArrowTrendingUpIcon,
    ClockIcon,
    UsersIcon,
    ChartPieIcon
  },
  setup() {
    // Reactive state
    const activeTab = ref('application_analytics')
    const successMessage = ref('')
    const stats = ref({})
    
    // Tabs configuration
    const tabs = computed(() => [
      { id: 'application_analytics', name: 'Application Analytics' },
      { id: 'conversion_tracking', name: 'Conversion Tracking' },
      { id: 'performance_metrics', name: 'Performance Metrics' }
    ])
    
    // Fetch functions
    const fetchStats = async () => {
      try {
        // Mock stats for now
        stats.value = {
          total_applications: 0,
          conversion_rate: 0,
          avg_processing_time: 0,
          enrolled_students: 0
        }
      } catch (error) {
        console.error('Error fetching stats:', error)
      }
    }
    
    // Utility functions
    const refreshAllData = () => {
      fetchStats()
    }
    
    const generateReport = () => {
      successMessage.value = 'Report generation started!'
      setTimeout(() => { successMessage.value = '' }, 3000)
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
      tabs,
      
      // Functions
      fetchStats,
      refreshAllData,
      generateReport
    }
  }
}
</script>
