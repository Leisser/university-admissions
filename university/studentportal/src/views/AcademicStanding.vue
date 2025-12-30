<template>
  <div class="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 py-8 px-4 sm:px-6 lg:px-8">
    <div class="max-w-7xl mx-auto">
      <!-- Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900">Academic Standing</h1>
        <p class="mt-2 text-sm text-gray-600">
          View your academic standing status and performance metrics
        </p>
      </div>

      <!-- Term Filter -->
      <div class="mb-6 bg-white rounded-lg shadow-sm p-4">
        <label for="term-select" class="block text-sm font-medium text-gray-700 mb-2">
          Select Academic Term
        </label>
        <select
          id="term-select"
          v-model="selectedTermId"
          class="block w-full max-w-md rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
        >
          <option :value="null">Current Term</option>
          <option v-for="term in terms" :key="term.id" :value="term.id">
            {{ term.name }} ({{ term.academicYear.name }})
          </option>
        </select>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="flex justify-center items-center py-12">
        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
      </div>

      <!-- No Standing Data -->
      <div v-else-if="!standing" class="bg-white rounded-lg shadow-sm p-8 text-center">
        <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
        <h3 class="mt-2 text-sm font-medium text-gray-900">No Academic Standing Data</h3>
        <p class="mt-1 text-sm text-gray-500">
          Academic standing information is not available for the selected term.
        </p>
      </div>

      <!-- Academic Standing Card -->
      <div v-else class="space-y-6">
        <!-- Main Standing Status -->
        <div class="bg-white rounded-lg shadow-lg overflow-hidden">
          <div :class="standingHeaderClass" class="px-6 py-8 text-center">
            <div class="flex justify-center mb-4">
              <component :is="standingIcon" class="h-16 w-16 text-white" />
            </div>
            <h2 class="text-3xl font-bold text-white">{{ standingLabel }}</h2>
            <p class="mt-2 text-white text-opacity-90">{{ standing.academicTerm.name }}</p>
          </div>

          <div class="px-6 py-6 bg-gray-50">
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
              <!-- Term GPA -->
              <div class="text-center">
                <p class="text-sm font-medium text-gray-500">Term GPA</p>
                <p class="mt-2 text-3xl font-bold text-gray-900">
                  {{ standing.termGpa ? Number(standing.termGpa).toFixed(2) : 'N/A' }}
                </p>
              </div>

              <!-- Cumulative GPA -->
              <div class="text-center">
                <p class="text-sm font-medium text-gray-500">Cumulative GPA</p>
                <p class="mt-2 text-3xl font-bold text-gray-900">
                  {{ standing.cumulativeGpa ? Number(standing.cumulativeGpa).toFixed(2) : 'N/A' }}
                </p>
              </div>

              <!-- Credits -->
              <div class="text-center">
                <p class="text-sm font-medium text-gray-500">Credits Earned</p>
                <p class="mt-2 text-3xl font-bold text-gray-900">
                  {{ standing.creditsEarned || 0 }} / {{ standing.creditsAttempted || 0 }}
                </p>
              </div>
            </div>
          </div>
        </div>

        <!-- Details Section -->
        <div class="bg-white rounded-lg shadow-sm p-6">
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Standing Details</h3>
          
          <dl class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <dt class="text-sm font-medium text-gray-500">Determination Date</dt>
              <dd class="mt-1 text-sm text-gray-900">
                {{ formatDate(standing.determinationDate) }}
              </dd>
            </div>

            <div>
              <dt class="text-sm font-medium text-gray-500">Effective Date</dt>
              <dd class="mt-1 text-sm text-gray-900">
                {{ formatDate(standing.effectiveDate) }}
              </dd>
            </div>

            <div v-if="standing.expirationDate">
              <dt class="text-sm font-medium text-gray-500">Expiration Date</dt>
              <dd class="mt-1 text-sm text-gray-900">
                {{ formatDate(standing.expirationDate) }}
              </dd>
            </div>

            <div v-if="standing.notificationSent">
              <dt class="text-sm font-medium text-gray-500">Notification Sent</dt>
              <dd class="mt-1 text-sm text-gray-900">
                {{ formatDate(standing.notificationSentDate) }}
              </dd>
            </div>
          </dl>

          <!-- Actions Required -->
          <div v-if="standing.actionsRequired" class="mt-6 p-4 bg-yellow-50 border-l-4 border-yellow-400 rounded">
            <div class="flex">
              <div class="flex-shrink-0">
                <svg class="h-5 w-5 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
                </svg>
              </div>
              <div class="ml-3">
                <h4 class="text-sm font-medium text-yellow-800">Actions Required</h4>
                <p class="mt-1 text-sm text-yellow-700">{{ standing.actionsRequired }}</p>
              </div>
            </div>
          </div>

          <!-- Comments -->
          <div v-if="standing.comments" class="mt-6 p-4 bg-blue-50 border-l-4 border-blue-400 rounded">
            <h4 class="text-sm font-medium text-blue-800">Comments</h4>
            <p class="mt-1 text-sm text-blue-700">{{ standing.comments }}</p>
          </div>

          <!-- Appeal Information -->
          <div v-if="standing.canAppeal" class="mt-6 p-4 bg-purple-50 border-l-4 border-purple-400 rounded">
            <div class="flex">
              <div class="flex-shrink-0">
                <svg class="h-5 w-5 text-purple-400" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
                </svg>
              </div>
              <div class="ml-3">
                <h4 class="text-sm font-medium text-purple-800">Appeal Available</h4>
                <p class="mt-1 text-sm text-purple-700">
                  You may appeal this standing decision. Deadline: {{ formatDate(standing.appealDeadline) }}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useQuery } from '@vue/apollo-composable'
import { GET_MY_ACADEMIC_STANDING, GET_ALL_TERMS } from '@/graphql/queries'
import {
  CheckCircleIcon,
  StarIcon,
  TrophyIcon,
  ExclamationTriangleIcon,
  XCircleIcon,
} from '@heroicons/vue/24/outline'

const selectedTermId = ref(null)

// Fetch terms for filter
const { result: termsResult } = useQuery(GET_ALL_TERMS)
const terms = computed(() => termsResult.value?.allAcademicTerms || [])

// Fetch academic standing
const { result, loading } = useQuery(GET_MY_ACADEMIC_STANDING, () => ({
  termId: selectedTermId.value
}), {
  fetchPolicy: 'cache-and-network'
})

const standing = computed(() => result.value?.myAcademicStanding)

// Standing display configuration
const standingConfig = {
  good_standing: {
    label: 'Good Standing',
    headerClass: 'bg-gradient-to-r from-green-500 to-green-600',
    icon: CheckCircleIcon
  },
  deans_list: {
    label: "Dean's List",
    headerClass: 'bg-gradient-to-r from-blue-500 to-blue-600',
    icon: StarIcon
  },
  honors: {
    label: 'Honors',
    headerClass: 'bg-gradient-to-r from-purple-500 to-purple-600',
    icon: TrophyIcon
  },
  probation: {
    label: 'Academic Probation',
    headerClass: 'bg-gradient-to-r from-yellow-500 to-yellow-600',
    icon: ExclamationTriangleIcon
  },
  warning: {
    label: 'Academic Warning',
    headerClass: 'bg-gradient-to-r from-orange-500 to-orange-600',
    icon: ExclamationTriangleIcon
  },
  suspension: {
    label: 'Academic Suspension',
    headerClass: 'bg-gradient-to-r from-red-500 to-red-600',
    icon: XCircleIcon
  },
  dismissal: {
    label: 'Academic Dismissal',
    headerClass: 'bg-gradient-to-r from-red-700 to-red-800',
    icon: XCircleIcon
  },
  readmission: {
    label: 'Readmission',
    headerClass: 'bg-gradient-to-r from-indigo-500 to-indigo-600',
    icon: CheckCircleIcon
  }
}

const standingLabel = computed(() => {
  if (!standing.value) return ''
  return standingConfig[standing.value.standing]?.label || standing.value.standing
})

const standingHeaderClass = computed(() => {
  if (!standing.value) return ''
  return standingConfig[standing.value.standing]?.headerClass || 'bg-gradient-to-r from-gray-500 to-gray-600'
})

const standingIcon = computed(() => {
  if (!standing.value) return CheckCircleIcon
  return standingConfig[standing.value.standing]?.icon || CheckCircleIcon
})

const formatDate = (dateString) => {
  if (!dateString) return 'N/A'
  return new Date(dateString).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}
</script>


