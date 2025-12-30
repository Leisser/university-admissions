<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div>
      <h1 class="text-2xl font-bold text-gray-900">Auto Processing</h1>
      <p class="text-gray-600">Configure and manage automated application processing</p>
    </div>

    <!-- Auto Processing Stats -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
      <Card class="p-6">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-primary-100 rounded-lg flex items-center justify-center">
              <span class="text-primary-600 text-lg">🤖</span>
            </div>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Auto Processed Today</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.auto_processed_today }}</p>
          </div>
        </div>
      </Card>

      <Card class="p-6">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-success-100 rounded-lg flex items-center justify-center">
              <span class="text-success-600 text-lg">✅</span>
            </div>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Auto Approved</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.auto_approved }}</p>
          </div>
        </div>
      </Card>

      <Card class="p-6">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-warning-100 rounded-lg flex items-center justify-center">
              <span class="text-warning-600 text-lg">⏳</span>
            </div>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Pending Review</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.pending_review }}</p>
          </div>
        </div>
      </Card>

      <Card class="p-6">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-error-100 rounded-lg flex items-center justify-center">
              <span class="text-error-600 text-lg">❌</span>
            </div>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Auto Rejected</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.auto_rejected }}</p>
          </div>
        </div>
      </Card>
    </div>

    <!-- Auto Processing Configuration -->
    <Card>
      <div class="px-6 py-4 border-b border-gray-200">
        <h3 class="text-lg font-medium text-gray-900">Auto Processing Configuration</h3>
      </div>
      <div class="p-6">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h4 class="text-md font-medium text-gray-900 mb-4">General Settings</h4>
            <div class="space-y-4">
              <div class="flex items-center">
                <input
                  v-model="config.auto_processing_enabled"
                  type="checkbox"
                  id="auto_processing_enabled"
                  class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                />
                <label for="auto_processing_enabled" class="ml-2 block text-sm text-gray-900">
                  Enable Auto Processing
                </label>
              </div>

              <div class="flex items-center">
                <input
                  v-model="config.auto_approval_enabled"
                  type="checkbox"
                  id="auto_approval_enabled"
                  class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                />
                <label for="auto_approval_enabled" class="ml-2 block text-sm text-gray-900">
                  Enable Auto Approval
                </label>
              </div>

              <div class="flex items-center">
                <input
                  v-model="config.auto_rejection_enabled"
                  type="checkbox"
                  id="auto_rejection_enabled"
                  class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                />
                <label for="auto_rejection_enabled" class="ml-2 block text-sm text-gray-900">
                  Enable Auto Rejection
                </label>
              </div>
            </div>
          </div>

          <div>
            <h4 class="text-md font-medium text-gray-900 mb-4">Processing Rules</h4>
            <div class="space-y-4">
              <Input
                v-model="config.minimum_gpa"
                type="number"
                step="0.1"
                label="Minimum GPA for Auto Approval"
                placeholder="3.0"
              />

              <Input
                v-model="config.maximum_processing_time"
                type="number"
                label="Maximum Processing Time (hours)"
                placeholder="24"
              />

              <Select
                v-model="config.default_status"
                label="Default Status for Unqualified"
                :options="statusOptions"
                placeholder="Select default status"
              />
            </div>
          </div>
        </div>

        <div class="mt-6 flex justify-end space-x-3">
          <Button variant="secondary" @click="resetConfig"> Reset to Defaults </Button>
          <Button @click="saveConfig" :loading="savingConfig"> Save Configuration </Button>
        </div>
      </div>
    </Card>

    <!-- Auto Processing Actions -->
    <Card>
      <div class="px-6 py-4 border-b border-gray-200">
        <h3 class="text-lg font-medium text-gray-900">Auto Processing Actions</h3>
      </div>
      <div class="p-6">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div class="text-center">
            <div
              class="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mx-auto mb-4"
            >
              <span class="text-primary-600 text-2xl">🔄</span>
            </div>
            <h4 class="text-lg font-medium text-gray-900 mb-2">Process All Pending</h4>
            <p class="text-gray-600 mb-4">Process all pending applications automatically</p>
            <Button @click="processAllPending" :loading="processingAll"> Process All </Button>
          </div>

          <div class="text-center">
            <div
              class="w-12 h-12 bg-success-100 rounded-lg flex items-center justify-center mx-auto mb-4"
            >
              <span class="text-success-600 text-2xl">✅</span>
            </div>
            <h4 class="text-lg font-medium text-gray-900 mb-2">Auto Approve Qualified</h4>
            <p class="text-gray-600 mb-4">Auto approve all qualified applications</p>
            <Button @click="autoApproveQualified" :loading="autoApproving"> Auto Approve </Button>
          </div>

          <div class="text-center">
            <div
              class="w-12 h-12 bg-warning-100 rounded-lg flex items-center justify-center mx-auto mb-4"
            >
              <span class="text-warning-600 text-2xl">📊</span>
            </div>
            <h4 class="text-lg font-medium text-gray-900 mb-2">Generate Report</h4>
            <p class="text-gray-600 mb-4">Generate auto processing report</p>
            <Button @click="generateReport" :loading="generatingReport"> Generate Report </Button>
          </div>
        </div>
      </div>
    </Card>

    <!-- Recent Auto Processing Logs -->
    <Card>
      <div class="px-6 py-4 border-b border-gray-200">
        <h3 class="text-lg font-medium text-gray-900">Recent Auto Processing Logs</h3>
      </div>
      <div class="p-6">
        <DataTable :columns="logColumns" :data="processingLogs" :loading="loadingLogs" />
      </div>
    </Card>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import DataTable from '@/components/ui/DataTable.vue'
import api from '@/services/api'

export default {
  name: 'AutoProcessing',
  components: {
    Card,
    Button,
    Input,
    Select,
    DataTable
  },
  setup() {
    const stats = ref({
      auto_processed_today: 0,
      auto_approved: 0,
      pending_review: 0,
      auto_rejected: 0
    })

    const processingLogs = ref([])
    const loadingLogs = ref(false)
    const savingConfig = ref(false)
    const processingAll = ref(false)
    const autoApproving = ref(false)
    const generatingReport = ref(false)

    const config = reactive({
      auto_processing_enabled: true,
      auto_approval_enabled: true,
      auto_rejection_enabled: false,
      minimum_gpa: 3.0,
      maximum_processing_time: 24,
      default_status: 'under_review'
    })

    const statusOptions = [
      { value: 'under_review', label: 'Under Review' },
      { value: 'rejected', label: 'Rejected' },
      { value: 'pending', label: 'Pending' }
    ]

    const logColumns = [
      {
        key: 'application_id',
        header: 'Application ID'
      },
      {
        key: 'student_name',
        header: 'Student Name'
      },
      {
        key: 'action',
        header: 'Action'
      },
      {
        key: 'status',
        header: 'Status',
        render: value => {
          const statusColors = {
            approved: 'bg-green-100 text-green-800',
            rejected: 'bg-red-100 text-red-800',
            under_review: 'bg-yellow-100 text-yellow-800'
          }
          return `<span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${statusColors[value] || 'bg-gray-100 text-gray-800'}">${value}</span>`
        }
      },
      {
        key: 'processed_at',
        header: 'Processed At',
        render: value => new Date(value).toLocaleString()
      }
    ]

    const fetchStats = async () => {
      try {
        const response = await api.get('/auto-processing/stats/')
        stats.value = response.data
      } catch (error) {
        console.error('Error fetching auto processing stats:', error)
      }
    }

    const fetchConfig = async () => {
      try {
        const response = await api.get('/auto-processing/config/')
        Object.assign(config, response.data)
      } catch (error) {
        console.error('Error fetching auto processing config:', error)
      }
    }

    const fetchProcessingLogs = async () => {
      loadingLogs.value = true
      try {
        const response = await api.get('/auto-processing/logs/')
        processingLogs.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching processing logs:', error)
      } finally {
        loadingLogs.value = false
      }
    }

    const saveConfig = async () => {
      savingConfig.value = true
      try {
        await api.post('/auto-processing/config/', config)
        // Show success message
      } catch (error) {
        console.error('Error saving config:', error)
      } finally {
        savingConfig.value = false
      }
    }

    const resetConfig = () => {
      Object.assign(config, {
        auto_processing_enabled: true,
        auto_approval_enabled: true,
        auto_rejection_enabled: false,
        minimum_gpa: 3.0,
        maximum_processing_time: 24,
        default_status: 'under_review'
      })
    }

    const processAllPending = async () => {
      processingAll.value = true
      try {
        await api.post('/auto-processing/process-all/')
        fetchStats()
        fetchProcessingLogs()
      } catch (error) {
        console.error('Error processing all pending:', error)
      } finally {
        processingAll.value = false
      }
    }

    const autoApproveQualified = async () => {
      autoApproving.value = true
      try {
        await api.post('/auto-processing/auto-approve/')
        fetchStats()
        fetchProcessingLogs()
      } catch (error) {
        console.error('Error auto approving:', error)
      } finally {
        autoApproving.value = false
      }
    }

    const generateReport = async () => {
      generatingReport.value = true
      try {
        const response = await api.get('/auto-processing/report/')
        // Download report
        const blob = new Blob([response.data], { type: 'application/pdf' })
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = 'auto-processing-report.pdf'
        a.click()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('Error generating report:', error)
      } finally {
        generatingReport.value = false
      }
    }

    onMounted(() => {
      fetchStats()
      fetchConfig()
      fetchProcessingLogs()
    })

    return {
      stats,
      processingLogs,
      loadingLogs,
      savingConfig,
      processingAll,
      autoApproving,
      generatingReport,
      config,
      statusOptions,
      logColumns,
      saveConfig,
      resetConfig,
      processAllPending,
      autoApproveQualified,
      generateReport
    }
  }
}
</script>
