<template>
  <div class="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 py-8 px-4 sm:px-6 lg:px-8">
    <div class="max-w-7xl mx-auto">
      <!-- Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900">Registration Holds</h1>
        <p class="mt-2 text-sm text-gray-600">
          View and resolve holds that may prevent you from registering for courses
        </p>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="flex justify-center items-center py-12">
        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
      </div>

      <!-- No Holds -->
      <div v-else-if="!holds || holds.length === 0" class="bg-white rounded-lg shadow-sm p-8 text-center">
        <div class="flex justify-center mb-4">
          <CheckCircleIcon class="h-16 w-16 text-green-500" />
        </div>
        <h3 class="text-lg font-medium text-gray-900">No Active Holds</h3>
        <p class="mt-2 text-sm text-gray-500">
          You have no registration holds. You are clear to register for courses.
        </p>
      </div>

      <!-- Holds List -->
      <div v-else class="space-y-6">
        <!-- Summary Card -->
        <div class="bg-white rounded-lg shadow-sm p-6">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-lg font-semibold text-gray-900">Active Holds</h2>
              <p class="mt-1 text-sm text-gray-500">
                You have {{ activeHolds.length }} active hold(s) that may prevent registration
              </p>
            </div>
            <div class="flex items-center space-x-2">
              <ExclamationTriangleIcon class="h-8 w-8 text-red-500" />
              <span class="text-3xl font-bold text-red-600">{{ activeHolds.length }}</span>
            </div>
          </div>
        </div>

        <!-- Hold Cards -->
        <div class="space-y-4">
          <div
            v-for="hold in holds"
            :key="hold.id"
            :class="[
              'bg-white rounded-lg shadow-sm overflow-hidden border-l-4',
              severityBorderClass(hold.severity)
            ]"
          >
            <div class="p-6">
              <!-- Header -->
              <div class="flex items-start justify-between">
                <div class="flex-1">
                  <div class="flex items-center space-x-3">
                    <component :is="holdTypeIcon(hold.holdType)" :class="severityIconClass(hold.severity)" class="h-6 w-6" />
                    <h3 class="text-lg font-semibold text-gray-900">{{ hold.title }}</h3>
                  </div>
                  <div class="mt-2 flex items-center space-x-4 text-sm text-gray-500">
                    <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium"
                          :class="holdTypeBadgeClass(hold.holdType)">
                      {{ formatHoldType(hold.holdType) }}
                    </span>
                    <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium"
                          :class="severityBadgeClass(hold.severity)">
                      {{ formatSeverity(hold.severity) }}
                    </span>
                    <span v-if="hold.isResolved" class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                      Resolved
                    </span>
                  </div>
                </div>
              </div>

              <!-- Description -->
              <div class="mt-4">
                <p class="text-sm text-gray-700">{{ hold.description }}</p>
              </div>

              <!-- Resolution Steps -->
              <div v-if="hold.resolutionSteps && !hold.isResolved" class="mt-4 p-4 bg-blue-50 rounded-lg">
                <h4 class="text-sm font-medium text-blue-900 mb-2">How to Resolve</h4>
                <p class="text-sm text-blue-700">{{ hold.resolutionSteps }}</p>
              </div>

              <!-- Contact Info -->
              <div v-if="hold.contactInfo && !hold.isResolved" class="mt-4 p-4 bg-gray-50 rounded-lg">
                <h4 class="text-sm font-medium text-gray-900 mb-2">Contact Information</h4>
                <p class="text-sm text-gray-700">{{ hold.contactInfo }}</p>
              </div>

              <!-- Resolution Info -->
              <div v-if="hold.isResolved" class="mt-4 p-4 bg-green-50 rounded-lg">
                <div class="flex items-start">
                  <CheckCircleIcon class="h-5 w-5 text-green-400 mt-0.5" />
                  <div class="ml-3">
                    <h4 class="text-sm font-medium text-green-900">Resolved</h4>
                    <p class="mt-1 text-sm text-green-700">
                      Resolved on {{ formatDate(hold.resolvedDate) }}
                      <span v-if="hold.resolvedBy">
                        by {{ hold.resolvedBy.firstName }} {{ hold.resolvedBy.lastName }}
                      </span>
                    </p>
                    <p v-if="hold.resolutionNotes" class="mt-2 text-sm text-green-700">
                      {{ hold.resolutionNotes }}
                    </p>
                  </div>
                </div>
              </div>

              <!-- Dates -->
              <div class="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                <div>
                  <dt class="font-medium text-gray-500">Effective Date</dt>
                  <dd class="mt-1 text-gray-900">{{ formatDate(hold.effectiveDate) }}</dd>
                </div>
                <div v-if="hold.expirationDate">
                  <dt class="font-medium text-gray-500">Expiration Date</dt>
                  <dd class="mt-1 text-gray-900">{{ formatDate(hold.expirationDate) }}</dd>
                </div>
                <div v-if="hold.placedBy">
                  <dt class="font-medium text-gray-500">Placed By</dt>
                  <dd class="mt-1 text-gray-900">
                    {{ hold.placedBy.firstName }} {{ hold.placedBy.lastName }}
                  </dd>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Resolved Holds Toggle -->
        <div v-if="resolvedHolds.length > 0" class="bg-white rounded-lg shadow-sm p-4">
          <button
            @click="showResolved = !showResolved"
            class="flex items-center justify-between w-full text-left"
          >
            <span class="text-sm font-medium text-gray-700">
              {{ showResolved ? 'Hide' : 'Show' }} Resolved Holds ({{ resolvedHolds.length }})
            </span>
            <ChevronDownIcon :class="{ 'transform rotate-180': showResolved }" class="h-5 w-5 text-gray-400" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useQuery } from '@vue/apollo-composable'
import { GET_MY_REGISTRATION_HOLDS } from '@/graphql/queries'
import {
  CheckCircleIcon,
  ExclamationTriangleIcon,
  BanknotesIcon,
  AcademicCapIcon,
  DocumentTextIcon,
  ShieldExclamationIcon,
  ChevronDownIcon,
} from '@heroicons/vue/24/outline'

const showResolved = ref(false)

// Fetch registration holds
const { result, loading } = useQuery(GET_MY_REGISTRATION_HOLDS, null, {
  fetchPolicy: 'cache-and-network'
})

const allHolds = computed(() => result.value?.myRegistrationHolds || [])
const activeHolds = computed(() => allHolds.value.filter(h => !h.isResolved))
const resolvedHolds = computed(() => allHolds.value.filter(h => h.isResolved))
const holds = computed(() => showResolved.value ? allHolds.value : activeHolds.value)

// Hold type icons
const holdTypeIcon = (type) => {
  const icons = {
    financial: BanknotesIcon,
    academic: AcademicCapIcon,
    administrative: DocumentTextIcon,
    disciplinary: ShieldExclamationIcon,
    health: ShieldExclamationIcon,
    advising: AcademicCapIcon,
  }
  return icons[type] || ExclamationTriangleIcon
}

// Severity styling
const severityBorderClass = (severity) => {
  const classes = {
    critical: 'border-red-500',
    high: 'border-orange-500',
    medium: 'border-yellow-500',
    low: 'border-blue-500',
  }
  return classes[severity] || 'border-gray-300'
}

const severityIconClass = (severity) => {
  const classes = {
    critical: 'text-red-500',
    high: 'text-orange-500',
    medium: 'text-yellow-500',
    low: 'text-blue-500',
  }
  return classes[severity] || 'text-gray-500'
}

const severityBadgeClass = (severity) => {
  const classes = {
    critical: 'bg-red-100 text-red-800',
    high: 'bg-orange-100 text-orange-800',
    medium: 'bg-yellow-100 text-yellow-800',
    low: 'bg-blue-100 text-blue-800',
  }
  return classes[severity] || 'bg-gray-100 text-gray-800'
}

const holdTypeBadgeClass = (type) => {
  const classes = {
    financial: 'bg-green-100 text-green-800',
    academic: 'bg-purple-100 text-purple-800',
    administrative: 'bg-blue-100 text-blue-800',
    disciplinary: 'bg-red-100 text-red-800',
    health: 'bg-pink-100 text-pink-800',
    advising: 'bg-indigo-100 text-indigo-800',
  }
  return classes[type] || 'bg-gray-100 text-gray-800'
}

// Formatters
const formatHoldType = (type) => {
  return type.split('_').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join(' ')
}

const formatSeverity = (severity) => {
  return severity.charAt(0).toUpperCase() + severity.slice(1)
}

const formatDate = (dateString) => {
  if (!dateString) return 'N/A'
  return new Date(dateString).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}
</script>


