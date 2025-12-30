<template>
  <div class="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 py-8 px-4 sm:px-6 lg:px-8">
    <div class="max-w-7xl mx-auto">
      <!-- Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900">My Waitlists</h1>
        <p class="mt-2 text-sm text-gray-600">
          Track your waitlist positions and enrollment status
        </p>
      </div>

      <!-- Filters -->
      <div class="mb-6 bg-white rounded-lg shadow-sm p-4">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label for="term-select" class="block text-sm font-medium text-gray-700 mb-2">
              Academic Term
            </label>
            <select
              id="term-select"
              v-model="selectedTermId"
              class="block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
            >
              <option :value="null">All Terms</option>
              <option v-for="term in terms" :key="term.id" :value="term.id">
                {{ term.name }} ({{ term.academicYear.name }})
              </option>
            </select>
          </div>

          <div>
            <label for="status-select" class="block text-sm font-medium text-gray-700 mb-2">
              Status
            </label>
            <select
              id="status-select"
              v-model="selectedStatus"
              class="block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm"
            >
              <option :value="null">Active Only</option>
              <option value="active">Active</option>
              <option value="enrolled">Enrolled from Waitlist</option>
              <option value="removed">Removed</option>
              <option value="expired">Expired</option>
            </select>
          </div>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="flex justify-center items-center py-12">
        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
      </div>

      <!-- No Waitlists -->
      <div v-else-if="!waitlists || waitlists.length === 0" class="bg-white rounded-lg shadow-sm p-8 text-center">
        <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
        </svg>
        <h3 class="mt-2 text-sm font-medium text-gray-900">No Waitlist Entries</h3>
        <p class="mt-1 text-sm text-gray-500">
          You are not currently on any course waitlists.
        </p>
      </div>

      <!-- Waitlists Table -->
      <div v-else class="space-y-6">
        <!-- Summary Card -->
        <div class="bg-white rounded-lg shadow-sm p-6">
          <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div class="text-center">
              <p class="text-sm font-medium text-gray-500">Active Waitlists</p>
              <p class="mt-2 text-3xl font-bold text-indigo-600">{{ activeCount }}</p>
            </div>
            <div class="text-center">
              <p class="text-sm font-medium text-gray-500">Enrolled from Waitlist</p>
              <p class="mt-2 text-3xl font-bold text-green-600">{{ enrolledCount }}</p>
            </div>
            <div class="text-center">
              <p class="text-sm font-medium text-gray-500">Average Position</p>
              <p class="mt-2 text-3xl font-bold text-gray-900">{{ averagePosition }}</p>
            </div>
          </div>
        </div>

        <!-- Waitlist Cards -->
        <div class="space-y-4">
          <div
            v-for="waitlist in waitlists"
            :key="waitlist.id"
            class="bg-white rounded-lg shadow-sm overflow-hidden border-l-4"
            :class="statusBorderClass(waitlist.status)"
          >
            <div class="p-6">
              <!-- Course Info -->
              <div class="flex items-start justify-between">
                <div class="flex-1">
                  <h3 class="text-lg font-semibold text-gray-900">
                    {{ waitlist.courseSection.course.code }} - {{ waitlist.courseSection.course.title }}
                  </h3>
                  <p class="mt-1 text-sm text-gray-500">
                    Section {{ waitlist.courseSection.sectionNumber }} •
                    {{ waitlist.courseSection.term.name }} •
                    {{ waitlist.courseSection.course.credits }} credits
                  </p>
                  <p v-if="waitlist.courseSection.instructor" class="mt-1 text-sm text-gray-500">
                    Instructor: {{ waitlist.courseSection.instructor.user.firstName }} {{ waitlist.courseSection.instructor.user.lastName }}
                  </p>
                </div>
                <div class="ml-4 flex-shrink-0">
                  <span
                    class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium"
                    :class="statusBadgeClass(waitlist.status)"
                  >
                    {{ formatStatus(waitlist.status) }}
                  </span>
                </div>
              </div>

              <!-- Position Info -->
              <div v-if="waitlist.status === 'active'" class="mt-4 p-4 bg-indigo-50 rounded-lg">
                <div class="flex items-center justify-between">
                  <div>
                    <p class="text-sm font-medium text-indigo-900">Waitlist Position</p>
                    <p class="mt-1 text-sm text-indigo-700">
                      Added on {{ formatDate(waitlist.addedDate) }}
                    </p>
                  </div>
                  <div class="text-right">
                    <p class="text-4xl font-bold text-indigo-600">#{{ waitlist.position }}</p>
                  </div>
                </div>
              </div>

              <!-- Enrolled Info -->
              <div v-if="waitlist.status === 'enrolled' && waitlist.enrolledDate" class="mt-4 p-4 bg-green-50 rounded-lg">
                <div class="flex items-start">
                  <CheckCircleIcon class="h-5 w-5 text-green-400 mt-0.5" />
                  <div class="ml-3">
                    <p class="text-sm font-medium text-green-900">Enrolled Successfully</p>
                    <p class="mt-1 text-sm text-green-700">
                      Enrolled on {{ formatDate(waitlist.enrolledDate) }}
                    </p>
                  </div>
                </div>
              </div>

              <!-- Removed Info -->
              <div v-if="waitlist.status === 'removed' && waitlist.removedDate" class="mt-4 p-4 bg-gray-50 rounded-lg">
                <p class="text-sm font-medium text-gray-900">Removed from Waitlist</p>
                <p class="mt-1 text-sm text-gray-700">
                  Removed on {{ formatDate(waitlist.removedDate) }}
                </p>
                <p v-if="waitlist.removalReason" class="mt-2 text-sm text-gray-600">
                  Reason: {{ waitlist.removalReason }}
                </p>
              </div>

              <!-- Notification Status -->
              <div v-if="waitlist.notificationSent" class="mt-4 flex items-center text-sm text-gray-500">
                <svg class="h-4 w-4 mr-2" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M10 2a6 6 0 00-6 6v3.586l-.707.707A1 1 0 004 14h12a1 1 0 00.707-1.707L16 11.586V8a6 6 0 00-6-6zM10 18a3 3 0 01-3-3h6a3 3 0 01-3 3z" />
                </svg>
                Notification sent on {{ formatDate(waitlist.notificationSentDate) }}
              </div>

              <!-- Notes -->
              <div v-if="waitlist.notes" class="mt-4 p-3 bg-yellow-50 border-l-2 border-yellow-400 rounded">
                <p class="text-sm text-yellow-800">{{ waitlist.notes }}</p>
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
import { GET_MY_WAITLISTS, GET_ALL_TERMS } from '@/graphql/queries'
import { CheckCircleIcon } from '@heroicons/vue/24/outline'

const selectedTermId = ref(null)
const selectedStatus = ref(null)

// Fetch terms for filter
const { result: termsResult } = useQuery(GET_ALL_TERMS)
const terms = computed(() => termsResult.value?.allAcademicTerms || [])

// Fetch waitlists
const { result, loading } = useQuery(GET_MY_WAITLISTS, () => ({
  termId: selectedTermId.value,
  status: selectedStatus.value
}), {
  fetchPolicy: 'cache-and-network'
})

const waitlists = computed(() => result.value?.myWaitlists || [])

// Statistics
const activeCount = computed(() =>
  waitlists.value.filter(w => w.status === 'active').length
)

const enrolledCount = computed(() =>
  waitlists.value.filter(w => w.status === 'enrolled').length
)

const averagePosition = computed(() => {
  const activeWaitlists = waitlists.value.filter(w => w.status === 'active')
  if (activeWaitlists.length === 0) return 'N/A'
  const sum = activeWaitlists.reduce((acc, w) => acc + w.position, 0)
  return Math.round(sum / activeWaitlists.length)
})

// Status styling
const statusBorderClass = (status) => {
  const classes = {
    active: 'border-indigo-500',
    enrolled: 'border-green-500',
    removed: 'border-gray-400',
    expired: 'border-red-500',
  }
  return classes[status] || 'border-gray-300'
}

const statusBadgeClass = (status) => {
  const classes = {
    active: 'bg-indigo-100 text-indigo-800',
    enrolled: 'bg-green-100 text-green-800',
    removed: 'bg-gray-100 text-gray-800',
    expired: 'bg-red-100 text-red-800',
  }
  return classes[status] || 'bg-gray-100 text-gray-800'
}

// Formatters
const formatStatus = (status) => {
  const labels = {
    active: 'Active',
    enrolled: 'Enrolled',
    removed: 'Removed',
    expired: 'Expired',
  }
  return labels[status] || status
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


