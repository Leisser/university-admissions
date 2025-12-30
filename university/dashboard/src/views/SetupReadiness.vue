<template>
  <div class="min-h-screen bg-gray-50/30 p-6">
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-bold text-gray-900 mb-2">Setup Readiness</h1>
      <p class="text-gray-600">Check if your university is ready to receive applications</p>
    </div>

    <!-- Status Banner -->
    <Card class="mb-6" v-if="readinessData">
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
      class="mb-6 border-yellow-300 bg-yellow-50"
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
        </div>
      </div>
    </Card>

    <!-- Setup Checks -->
    <Card title="Configuration Checks" :icon="ClipboardDocumentCheckIcon" class="mb-6">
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
    </Card>

    <!-- Quick Actions -->
    <Card title="Quick Actions" :icon="BoltIcon">
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Button
          variant="outline"
          @click="navigateTo('intakes')"
          class="flex items-center justify-center space-x-2"
        >
          <CalendarIcon class="h-5 w-5" />
          <span>Manage Intakes</span>
        </Button>
        <Button
          variant="outline"
          @click="navigateTo('programs')"
          class="flex items-center justify-center space-x-2"
        >
          <AcademicCapIcon class="h-5 w-5" />
          <span>Manage Programs</span>
        </Button>
        <Button
          variant="outline"
          @click="navigateTo('program-intakes')"
          class="flex items-center justify-center space-x-2"
        >
          <LinkIcon class="h-5 w-5" />
          <span>Program Intakes</span>
        </Button>
        <Button
          variant="outline"
          @click="refreshStatus"
          :loading="loading"
          class="flex items-center justify-center space-x-2"
        >
          <ArrowPathIcon class="h-5 w-5" />
          <span>Refresh Status</span>
        </Button>
      </div>
    </Card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import Card from '@/components/ui/Card.vue'
import Badge from '@/components/ui/Badge.vue'
import Button from '@/components/ui/Button.vue'
import api from '@/services/api'
import {
  CheckCircleIcon,
  ExclamationTriangleIcon,
  XCircleIcon,
  InformationCircleIcon,
  ClipboardDocumentCheckIcon,
  BoltIcon,
  CalendarIcon,
  AcademicCapIcon,
  LinkIcon,
  ArrowPathIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'SetupReadiness',
  components: {
    Card,
    Badge,
    Button,
    CheckCircleIcon,
    ExclamationTriangleIcon,
    XCircleIcon,
    InformationCircleIcon,
    ClipboardDocumentCheckIcon,
    BoltIcon,
    CalendarIcon,
    AcademicCapIcon,
    LinkIcon,
    ArrowPathIcon
  },
  setup() {
    const router = useRouter()
    const readinessData = ref(null)
    const loading = ref(false)
    const error = ref(null)

    const fetchReadinessStatus = async () => {
      loading.value = true
      error.value = null
      try {
        const response = await api.get('/admissions/dashboard/setup_readiness/')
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

    const navigateTo = (route) => {
      router.push(`/dashboard/${route}`)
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

    return {
      readinessData,
      loading,
      error,
      refreshStatus,
      navigateTo,
      formatCheckName,
      getCheckStatusText,
      getCheckBadgeVariant,
      getCheckIcon,
      getCheckIconClass,
      getCheckCardClass
    }
  }
}
</script>

<style scoped>
/* Add any custom styles here */
</style>


