<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">University Setup Status</h1>
        <p class="text-gray-600">View the current setup status of the university</p>
      </div>
      <button
        @click="refreshStatus"
        :disabled="loading"
        class="btn btn-secondary flex items-center space-x-2"
      >
        <ArrowPathIcon :class="['h-5 w-5', loading && 'animate-spin']" />
        <span>Refresh</span>
      </button>
    </div>

    <!-- Status Banner -->
    <Card v-if="readinessData" class="border-2" :class="readinessData.is_ready ? 'border-green-300 bg-green-50' : 'border-yellow-300 bg-yellow-50'">
      <div class="flex items-center justify-between">
        <div class="flex items-center space-x-4">
          <div
            :class="[
              'w-16 h-16 rounded-full flex items-center justify-center',
              readinessData.is_ready
                ? 'bg-green-100'
                : 'bg-yellow-100'
            ]"
          >
            <CheckCircleIcon
              v-if="readinessData.is_ready"
              class="h-8 w-8 text-green-600"
            />
            <ExclamationTriangleIcon
              v-else
              class="h-8 w-8 text-yellow-600"
            />
          </div>
          <div>
            <h2 class="text-xl font-semibold text-gray-900">
              {{ readinessData.message }}
            </h2>
            <p class="text-sm text-gray-600">
              {{ readinessData.university?.name }} ({{ readinessData.university?.code }})
            </p>
          </div>
        </div>
        <Badge
          :variant="readinessData.is_ready ? 'success' : 'warning'"
          size="lg"
        >
          {{ readinessData.is_ready ? 'Ready' : 'Not Ready' }}
        </Badge>
      </div>
    </Card>

    <!-- Missing Items Alert -->
    <Card
      v-if="readinessData && readinessData.missing_items && readinessData.missing_items.length > 0"
      class="border-yellow-300 bg-yellow-50"
    >
      <div class="flex items-start space-x-3">
        <ExclamationTriangleIcon class="h-6 w-6 text-yellow-600 flex-shrink-0 mt-0.5" />
        <div>
          <h3 class="font-semibold text-yellow-900 mb-1">Missing Required Configurations</h3>
          <ul class="list-disc list-inside text-yellow-800 space-y-1">
            <li v-for="item in readinessData.missing_items" :key="item">
              {{ item }}
            </li>
          </ul>
          <p class="text-sm text-yellow-700 mt-2">
            Contact your administrator to complete these configurations.
          </p>
        </div>
      </div>
    </Card>

    <!-- Setup Checks -->
    <Card title="Configuration Checks" class="mb-6">
      <div class="space-y-4" v-if="readinessData && readinessData.checks">
        <div
          v-for="(check, key) in readinessData.checks"
          :key="key"
          class="flex items-start justify-between p-4 rounded-lg border"
          :class="getCheckCardClass(check.status)"
        >
          <div class="flex-1">
            <div class="flex items-center space-x-3 mb-1">
              <component
                :is="getCheckIcon(check.status)"
                :class="['h-5 w-5', getCheckIconClass(check.status)]"
              />
              <h3 class="font-semibold text-gray-900 capitalize">
                {{ formatCheckName(key) }}
              </h3>
              <Badge :variant="getCheckBadgeVariant(check.status)" size="sm">
                {{ getCheckStatusText(check.status) }}
              </Badge>
            </div>
            <p class="text-sm text-gray-600 mt-1">{{ check.message }}</p>
            <div v-if="check.count !== undefined" class="text-xs text-gray-500 mt-1">
              Count: {{ check.count }}
              <span v-if="check.open_count !== undefined">
                ({{ check.open_count }} open)
              </span>
            </div>
          </div>
        </div>
      </div>
      <div v-else-if="loading" class="text-center py-8">
        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
        <p class="mt-4 text-gray-600">Loading setup status...</p>
      </div>
      <div v-else-if="error" class="text-center py-8">
        <ExclamationTriangleIcon class="h-12 w-12 text-red-500 mx-auto mb-4" />
        <p class="text-red-600">{{ error }}</p>
      </div>
    </Card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import Card from '@/components/ui/Card.vue'
import Badge from '@/components/ui/Badge.vue'
import {
  CheckCircleIcon,
  ExclamationTriangleIcon,
  XCircleIcon,
  InformationCircleIcon,
  ArrowPathIcon
} from '@heroicons/vue/24/outline'

const readinessData = ref(null)
const loading = ref(false)
const error = ref(null)

// API helper function using fetch
const apiGet = async (url) => {
  const response = await fetch(`/api${url}`, {
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json'
    }
  })
  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`)
  }
  return { data: await response.json(), status: response.status }
}

const fetchReadinessStatus = async () => {
  loading.value = true
  error.value = null
  try {
    const response = await apiGet('/admissions/dashboard/setup_readiness/')
    readinessData.value = response.data
  } catch (err) {
    console.error('Error fetching setup readiness:', err)
    error.value = err.response?.data?.error || 'Failed to fetch setup status'
  } finally {
    loading.value = false
  }
}

const refreshStatus = () => {
  fetchReadinessStatus()
}

const formatCheckName = (key) => {
  return key
    .split('_')
    .map(word => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ')
}

const getCheckStatusText = (status) => {
  const statusMap = {
    complete: 'Complete',
    missing: 'Missing',
    partial: 'Partial',
    recommended: 'Recommended'
  }
  return statusMap[status] || status
}

const getCheckBadgeVariant = (status) => {
  const variantMap = {
    complete: 'success',
    missing: 'error',
    partial: 'warning',
    recommended: 'info'
  }
  return variantMap[status] || 'default'
}

const getCheckIcon = (status) => {
  if (status === 'complete') return CheckCircleIcon
  if (status === 'missing') return XCircleIcon
  if (status === 'recommended') return InformationCircleIcon
  return ExclamationTriangleIcon
}

const getCheckIconClass = (status) => {
  const classMap = {
    complete: 'text-green-600',
    missing: 'text-red-600',
    partial: 'text-yellow-600',
    recommended: 'text-blue-600'
  }
  return classMap[status] || 'text-gray-600'
}

const getCheckCardClass = (status) => {
  const classMap = {
    complete: 'border-green-200 bg-green-50',
    missing: 'border-red-200 bg-red-50',
    partial: 'border-yellow-200 bg-yellow-50',
    recommended: 'border-blue-200 bg-blue-50'
  }
  return classMap[status] || 'border-gray-200 bg-white'
}

onMounted(() => {
  fetchReadinessStatus()
})
</script>

<style scoped>
.btn {
  @apply inline-flex items-center justify-center px-4 py-2 border border-transparent text-sm font-medium rounded-lg focus:outline-none focus:ring-2 focus:ring-offset-2 transition-colors duration-200;
}

.btn-secondary {
  @apply btn bg-white text-gray-700 border-gray-300 hover:bg-gray-50 focus:ring-indigo-500;
}

.btn:disabled {
  @apply opacity-50 cursor-not-allowed;
}
</style>


