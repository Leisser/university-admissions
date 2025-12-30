<template>
  <div class="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 py-8 px-4 sm:px-6 lg:px-8">
    <div class="max-w-5xl mx-auto">
      <!-- Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900">Registration Appointment</h1>
        <p class="mt-2 text-sm text-gray-600">
          View your registration time slot and priority information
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
          <option :value="null">Next Available Term</option>
          <option v-for="term in upcomingTerms" :key="term.id" :value="term.id">
            {{ term.name }} ({{ term.academicYear.name }})
          </option>
        </select>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="flex justify-center items-center py-12">
        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
      </div>

      <!-- No Appointment -->
      <div v-else-if="!appointment" class="bg-white rounded-lg shadow-sm p-8 text-center">
        <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
        </svg>
        <h3 class="mt-2 text-sm font-medium text-gray-900">No Registration Appointment</h3>
        <p class="mt-1 text-sm text-gray-500">
          No registration appointment has been assigned for the selected term.
        </p>
      </div>

      <!-- Appointment Card -->
      <div v-else class="space-y-6">
        <!-- Main Appointment Card -->
        <div class="bg-white rounded-lg shadow-lg overflow-hidden">
          <!-- Header with Priority -->
          <div class="bg-gradient-to-r from-indigo-500 to-purple-600 px-6 py-8 text-center">
            <div class="flex justify-center mb-4">
              <ClockIcon class="h-16 w-16 text-white" />
            </div>
            <h2 class="text-2xl font-bold text-white">Your Registration Window</h2>
            <p class="mt-2 text-white text-opacity-90">{{ appointment.academicTerm.name }}</p>
            <div v-if="appointment.priorityGroup" class="mt-4">
              <span class="inline-flex items-center px-4 py-2 rounded-full text-sm font-medium bg-white bg-opacity-20 text-white">
                {{ appointment.priorityGroup }}
              </span>
            </div>
          </div>

          <!-- Appointment Time -->
          <div class="px-6 py-8 bg-gray-50">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
              <!-- Start Time -->
              <div class="text-center">
                <p class="text-sm font-medium text-gray-500 mb-2">Registration Opens</p>
                <div class="p-4 bg-white rounded-lg shadow-sm">
                  <p class="text-2xl font-bold text-indigo-600">
                    {{ formatTime(appointment.appointmentStart) }}
                  </p>
                  <p class="mt-1 text-sm text-gray-600">
                    {{ formatDate(appointment.appointmentStart) }}
                  </p>
                </div>
                <div v-if="timeUntilStart" class="mt-3">
                  <p class="text-xs text-gray-500">{{ timeUntilStart }}</p>
                </div>
              </div>

              <!-- End Time -->
              <div v-if="appointment.appointmentEnd" class="text-center">
                <p class="text-sm font-medium text-gray-500 mb-2">Registration Closes</p>
                <div class="p-4 bg-white rounded-lg shadow-sm">
                  <p class="text-2xl font-bold text-red-600">
                    {{ formatTime(appointment.appointmentEnd) }}
                  </p>
                  <p class="mt-1 text-sm text-gray-600">
                    {{ formatDate(appointment.appointmentEnd) }}
                  </p>
                </div>
                <div v-if="timeUntilEnd" class="mt-3">
                  <p class="text-xs text-gray-500">{{ timeUntilEnd }}</p>
                </div>
              </div>
            </div>

            <!-- Status Banner -->
            <div v-if="registrationStatus" class="mt-6 p-4 rounded-lg" :class="statusBannerClass">
              <div class="flex items-center justify-center">
                <component :is="statusIcon" class="h-6 w-6 mr-3" :class="statusIconClass" />
                <p class="text-sm font-medium" :class="statusTextClass">{{ registrationStatus }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Details Card -->
        <div class="bg-white rounded-lg shadow-sm p-6">
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Appointment Details</h3>
          
          <dl class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <dt class="text-sm font-medium text-gray-500">Priority Level</dt>
              <dd class="mt-1 text-sm text-gray-900">
                <div class="flex items-center">
                  <span class="text-2xl font-bold text-indigo-600 mr-2">{{ appointment.priorityLevel }}</span>
                  <span class="text-gray-500">(Higher = Earlier Registration)</span>
                </div>
              </dd>
            </div>

            <div v-if="appointment.assignedReason">
              <dt class="text-sm font-medium text-gray-500">Assignment Reason</dt>
              <dd class="mt-1 text-sm text-gray-900">{{ appointment.assignedReason }}</dd>
            </div>

            <div>
              <dt class="text-sm font-medium text-gray-500">Academic Term</dt>
              <dd class="mt-1 text-sm text-gray-900">
                {{ appointment.academicTerm.name }} ({{ appointment.academicTerm.academicYear.name }})
              </dd>
            </div>

            <div>
              <dt class="text-sm font-medium text-gray-500">Term Dates</dt>
              <dd class="mt-1 text-sm text-gray-900">
                {{ formatDate(appointment.academicTerm.startDate) }} - {{ formatDate(appointment.academicTerm.endDate) }}
              </dd>
            </div>
          </dl>

          <!-- Notification Status -->
          <div v-if="appointment.notificationSent" class="mt-6 p-4 bg-blue-50 rounded-lg">
            <div class="flex items-start">
              <svg class="h-5 w-5 text-blue-400 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path d="M10 2a6 6 0 00-6 6v3.586l-.707.707A1 1 0 004 14h12a1 1 0 00.707-1.707L16 11.586V8a6 6 0 00-6-6zM10 18a3 3 0 01-3-3h6a3 3 0 01-3 3z" />
              </svg>
              <div class="ml-3">
                <p class="text-sm font-medium text-blue-900">Notification Sent</p>
                <p class="mt-1 text-sm text-blue-700">
                  You were notified about this appointment on {{ formatDate(appointment.notificationSentDate) }}
                </p>
              </div>
            </div>
          </div>
        </div>

        <!-- Tips Card -->
        <div class="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg shadow-sm p-6">
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Registration Tips</h3>
          <ul class="space-y-3 text-sm text-gray-700">
            <li class="flex items-start">
              <svg class="h-5 w-5 text-indigo-500 mr-2 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
              </svg>
              <span>Plan your schedule in advance and have backup courses ready</span>
            </li>
            <li class="flex items-start">
              <svg class="h-5 w-5 text-indigo-500 mr-2 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
              </svg>
              <span>Check for any registration holds before your appointment time</span>
            </li>
            <li class="flex items-start">
              <svg class="h-5 w-5 text-indigo-500 mr-2 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
              </svg>
              <span>Register as soon as your window opens for the best course selection</span>
            </li>
            <li class="flex items-start">
              <svg class="h-5 w-5 text-indigo-500 mr-2 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
              </svg>
              <span>Meet with your academic advisor if you need help planning your schedule</span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useQuery } from '@vue/apollo-composable'
import { GET_MY_REGISTRATION_APPOINTMENT, GET_ALL_TERMS } from '@/graphql/queries'
import {
  ClockIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon,
  XCircleIcon,
} from '@heroicons/vue/24/outline'

const selectedTermId = ref(null)

// Fetch all terms
const { result: termsResult } = useQuery(GET_ALL_TERMS)
const allTerms = computed(() => termsResult.value?.allAcademicTerms || [])

// Filter for upcoming terms
const upcomingTerms = computed(() => {
  const now = new Date()
  return allTerms.value.filter(term => new Date(term.startDate) >= now)
})

// Fetch registration appointment
const { result, loading } = useQuery(GET_MY_REGISTRATION_APPOINTMENT, () => ({
  termId: selectedTermId.value
}), {
  fetchPolicy: 'cache-and-network'
})

const appointment = computed(() => result.value?.myRegistrationAppointment)

// Time calculations
const now = ref(new Date())
setInterval(() => {
  now.value = new Date()
}, 60000) // Update every minute

const timeUntilStart = computed(() => {
  if (!appointment.value) return null
  const start = new Date(appointment.value.appointmentStart)
  const diff = start - now.value

  if (diff < 0) return null

  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))

  if (days > 0) return `Opens in ${days} day${days > 1 ? 's' : ''}`
  if (hours > 0) return `Opens in ${hours} hour${hours > 1 ? 's' : ''}`
  return 'Opens soon'
})

const timeUntilEnd = computed(() => {
  if (!appointment.value?.appointmentEnd) return null
  const end = new Date(appointment.value.appointmentEnd)
  const diff = end - now.value

  if (diff < 0) return null

  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))

  if (days > 0) return `Closes in ${days} day${days > 1 ? 's' : ''}`
  if (hours > 0) return `Closes in ${hours} hour${hours > 1 ? 's' : ''}`
  return 'Closes soon'
})

const registrationStatus = computed(() => {
  if (!appointment.value) return null

  const start = new Date(appointment.value.appointmentStart)
  const end = appointment.value.appointmentEnd ? new Date(appointment.value.appointmentEnd) : null
  const current = now.value

  if (current < start) return 'Registration Not Yet Open'
  if (end && current > end) return 'Registration Window Closed'
  return 'Registration Window Open - Register Now!'
})

const statusBannerClass = computed(() => {
  if (!registrationStatus.value) return ''
  if (registrationStatus.value.includes('Open')) return 'bg-green-50 border border-green-200'
  if (registrationStatus.value.includes('Closed')) return 'bg-red-50 border border-red-200'
  return 'bg-yellow-50 border border-yellow-200'
})

const statusIcon = computed(() => {
  if (!registrationStatus.value) return ClockIcon
  if (registrationStatus.value.includes('Open')) return CheckCircleIcon
  if (registrationStatus.value.includes('Closed')) return XCircleIcon
  return ExclamationTriangleIcon
})

const statusIconClass = computed(() => {
  if (!registrationStatus.value) return 'text-gray-500'
  if (registrationStatus.value.includes('Open')) return 'text-green-500'
  if (registrationStatus.value.includes('Closed')) return 'text-red-500'
  return 'text-yellow-500'
})

const statusTextClass = computed(() => {
  if (!registrationStatus.value) return 'text-gray-700'
  if (registrationStatus.value.includes('Open')) return 'text-green-700'
  if (registrationStatus.value.includes('Closed')) return 'text-red-700'
  return 'text-yellow-700'
})

// Formatters
const formatDate = (dateString) => {
  if (!dateString) return 'N/A'
  return new Date(dateString).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

const formatTime = (dateString) => {
  if (!dateString) return 'N/A'
  return new Date(dateString).toLocaleTimeString('en-US', {
    hour: 'numeric',
    minute: '2-digit',
    hour12: true
  })
}
</script>


