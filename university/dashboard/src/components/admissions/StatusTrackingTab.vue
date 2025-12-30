<template>
  <div>
    <!-- Status Overview -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
      <div class="bg-white p-4 rounded-lg shadow">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-yellow-100 rounded-full flex items-center justify-center">
              <ClockIcon class="w-5 h-5 text-yellow-600" />
            </div>
          </div>
          <div class="ml-3">
            <p class="text-sm font-medium text-gray-500">Pending</p>
            <p class="text-lg font-semibold text-gray-900">{{ statusCounts.pending || 0 }}</p>
          </div>
        </div>
      </div>

      <div class="bg-white p-4 rounded-lg shadow">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
              <CheckCircleIcon class="w-5 h-5 text-blue-600" />
            </div>
          </div>
          <div class="ml-3">
            <p class="text-sm font-medium text-gray-500">Accepted</p>
            <p class="text-lg font-semibold text-gray-900">{{ statusCounts.accepted || 0 }}</p>
          </div>
        </div>
      </div>

      <div class="bg-white p-4 rounded-lg shadow">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center">
              <CheckCircleIcon class="w-5 h-5 text-green-600" />
            </div>
          </div>
          <div class="ml-3">
            <p class="text-sm font-medium text-gray-500">Confirmed</p>
            <p class="text-lg font-semibold text-gray-900">{{ statusCounts.confirmed || 0 }}</p>
          </div>
        </div>
      </div>

      <div class="bg-white p-4 rounded-lg shadow">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-purple-100 rounded-full flex items-center justify-center">
              <AcademicCapIcon class="w-5 h-5 text-purple-600" />
            </div>
          </div>
          <div class="ml-3">
            <p class="text-sm font-medium text-gray-500">Enrolled</p>
            <p class="text-lg font-semibold text-gray-900">{{ statusCounts.enrolled || 0 }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Filters -->
    <div class="mb-6 bg-gray-50 p-4 rounded-lg">
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Search</label>
          <input
            v-model="filters.search"
            type="text"
            placeholder="Search admissions..."
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Status</label>
          <select
            v-model="filters.status"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Statuses</option>
            <option value="pending">Pending</option>
            <option value="accepted">Accepted</option>
            <option value="confirmed">Confirmed</option>
            <option value="enrolled">Enrolled</option>
            <option value="deferred">Deferred</option>
            <option value="withdrawn">Withdrawn</option>
            <option value="rejected">Rejected</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Program Intake</label>
          <select
            v-model="filters.program_intake"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Program Intakes</option>
            <option v-for="intake in programIntakes" :key="intake.id" :value="intake.id">
              {{ intake.program?.name }} - {{ intake.intake?.name }}
            </option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Date From</label>
          <input
            v-model="filters.date_from"
            type="date"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
      </div>

      <div class="mt-4 flex justify-between">
        <div class="flex space-x-2">
          <button
            @click="$emit('apply-filters')"
            class="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            Apply Filters
          </button>
          <button
            @click="$emit('clear-filters')"
            class="px-4 py-2 bg-gray-300 text-gray-700 rounded-md hover:bg-gray-400 focus:outline-none focus:ring-2 focus:ring-gray-500"
          >
            Clear Filters
          </button>
        </div>
      </div>
    </div>

    <!-- Status Tracking Table -->
    <div class="bg-white shadow overflow-hidden sm:rounded-md">
      <div v-if="loading" class="p-6 text-center">
        <div
          class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"
        ></div>
        <p class="mt-2 text-gray-600">Loading status tracking...</p>
      </div>

      <div v-else-if="admissions.length === 0" class="p-6 text-center">
        <ChartBarIcon class="mx-auto h-12 w-12 text-gray-400" />
        <h3 class="mt-2 text-sm font-medium text-gray-900">No admissions found</h3>
        <p class="mt-1 text-sm text-gray-500">No admissions match your current filters.</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Student
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Program Intake
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Current Status
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Timeline
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Actions
              </th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr v-for="admission in admissions" :key="admission.id" class="hover:bg-gray-50">
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="flex items-center">
                  <div class="flex-shrink-0 h-10 w-10">
                    <div
                      class="h-10 w-10 rounded-full bg-gray-300 flex items-center justify-center"
                    >
                      <span class="text-sm font-medium text-gray-700">
                        {{ getInitials(admission.user?.first_name, admission.user?.last_name) }}
                      </span>
                    </div>
                  </div>
                  <div class="ml-4">
                    <div class="text-sm font-medium text-gray-900">
                      {{ admission.user?.first_name }} {{ admission.user?.last_name }}
                    </div>
                    <div class="text-sm text-gray-500">
                      {{ admission.uni_id }}
                    </div>
                  </div>
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm text-gray-900">
                  {{ admission.program_intake?.program?.name || 'N/A' }}
                </div>
                <div class="text-sm text-gray-500">
                  {{ admission.program_intake?.intake?.name || 'N/A' }}
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  :class="getStatusBadgeClass(admission.admission_status)"
                  class="inline-flex px-2 py-1 text-xs font-semibold rounded-full"
                >
                  {{ getStatusDisplay(admission.admission_status) }}
                </span>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm text-gray-900">
                  <div v-if="admission.admission_date">
                    Admitted: {{ formatDate(admission.admission_date) }}
                  </div>
                  <div v-if="admission.confirmation_date">
                    Confirmed: {{ formatDate(admission.confirmation_date) }}
                  </div>
                  <div v-if="admission.enrollment_date">
                    Enrolled: {{ formatDate(admission.enrollment_date) }}
                  </div>
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                <div class="flex items-center space-x-2">
                  <select
                    @change="updateStatus(admission, $event.target.value)"
                    :value="admission.admission_status"
                    class="text-sm border border-gray-300 rounded px-2 py-1 focus:outline-none focus:ring-2 focus:ring-primary-500"
                  >
                    <option value="pending">Pending</option>
                    <option value="accepted">Accepted</option>
                    <option value="confirmed">Confirmed</option>
                    <option value="enrolled">Enrolled</option>
                    <option value="deferred">Deferred</option>
                    <option value="withdrawn">Withdrawn</option>
                    <option value="rejected">Rejected</option>
                  </select>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'
import {
  ClockIcon,
  CheckCircleIcon,
  AcademicCapIcon,
  ChartBarIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'StatusTrackingTab',
  components: {
    ClockIcon,
    CheckCircleIcon,
    AcademicCapIcon,
    ChartBarIcon
  },
  props: {
    admissions: {
      type: Array,
      default: () => []
    },
    loading: {
      type: Boolean,
      default: false
    },
    filters: {
      type: Object,
      default: () => ({})
    },
    programIntakes: {
      type: Array,
      default: () => []
    }
  },
  emits: ['apply-filters', 'clear-filters', 'update-status'],
  setup(props, { emit }) {
    const statusCounts = computed(() => {
      const counts = {}
      props.admissions.forEach(admission => {
        const status = admission.admission_status
        counts[status] = (counts[status] || 0) + 1
      })
      return counts
    })

    const getInitials = (firstName, lastName) => {
      return `${firstName?.charAt(0) || ''}${lastName?.charAt(0) || ''}`.toUpperCase()
    }

    const getStatusBadgeClass = status => {
      const classes = {
        pending: 'bg-yellow-100 text-yellow-800',
        accepted: 'bg-blue-100 text-blue-800',
        confirmed: 'bg-green-100 text-green-800',
        enrolled: 'bg-purple-100 text-purple-800',
        deferred: 'bg-orange-100 text-orange-800',
        withdrawn: 'bg-gray-100 text-gray-800',
        rejected: 'bg-red-100 text-red-800'
      }
      return classes[status] || 'bg-gray-100 text-gray-800'
    }

    const getStatusDisplay = status => {
      const displays = {
        pending: 'Pending',
        accepted: 'Accepted',
        confirmed: 'Confirmed',
        enrolled: 'Enrolled',
        deferred: 'Deferred',
        withdrawn: 'Withdrawn',
        rejected: 'Rejected'
      }
      return displays[status] || status
    }

    const formatDate = dateString => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString()
    }

    const updateStatus = (admission, newStatus) => {
      emit('update-status', admission, newStatus)
    }

    return {
      statusCounts,
      getInitials,
      getStatusBadgeClass,
      getStatusDisplay,
      formatDate,
      updateStatus
    }
  }
}
</script>
