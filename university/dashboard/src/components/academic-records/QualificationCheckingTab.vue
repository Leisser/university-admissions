<template>
  <div>
    <!-- Qualification Checking Overview -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
      <div class="bg-white p-4 rounded-lg shadow">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
              <MagnifyingGlassIcon class="w-5 h-5 text-blue-600" />
            </div>
          </div>
          <div class="ml-3">
            <p class="text-sm font-medium text-gray-500">Total Checked</p>
            <p class="text-lg font-semibold text-gray-900">
              {{ checkingCounts.total_checked || 0 }}
            </p>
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
            <p class="text-sm font-medium text-gray-500">Qualified</p>
            <p class="text-lg font-semibold text-gray-900">{{ checkingCounts.qualified || 0 }}</p>
          </div>
        </div>
      </div>

      <div class="bg-white p-4 rounded-lg shadow">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-red-100 rounded-full flex items-center justify-center">
              <XCircleIcon class="w-5 h-5 text-red-600" />
            </div>
          </div>
          <div class="ml-3">
            <p class="text-sm font-medium text-gray-500">Not Qualified</p>
            <p class="text-lg font-semibold text-gray-900">
              {{ checkingCounts.not_qualified || 0 }}
            </p>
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
            placeholder="Search records..."
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Qualification Type</label>
          <select
            v-model="filters.qualification_type"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Types</option>
            <option value="certificate">Certificate</option>
            <option value="diploma">Diploma</option>
            <option value="bachelor">Bachelor's Degree</option>
            <option value="master">Master's Degree</option>
            <option value="phd">PhD</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Institution</label>
          <input
            v-model="filters.institution"
            type="text"
            placeholder="Institution name..."
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">GPA Range</label>
          <select
            v-model="filters.gpa_range"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All GPAs</option>
            <option value="3.5-4.0">3.5 - 4.0</option>
            <option value="3.0-3.4">3.0 - 3.4</option>
            <option value="2.5-2.9">2.5 - 2.9</option>
            <option value="2.0-2.4">2.0 - 2.4</option>
            <option value="below-2.0">Below 2.0</option>
          </select>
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

    <!-- Qualification Checking Table -->
    <div class="bg-white shadow overflow-hidden sm:rounded-md">
      <div v-if="loading" class="p-6 text-center">
        <div
          class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"
        ></div>
        <p class="mt-2 text-gray-600">Loading qualification checking...</p>
      </div>

      <div v-else-if="records.length === 0" class="p-6 text-center">
        <AcademicCapIcon class="mx-auto h-12 w-12 text-gray-400" />
        <h3 class="mt-2 text-sm font-medium text-gray-900">No qualification records found</h3>
        <p class="mt-1 text-sm text-gray-500">
          No qualification records match your current filters.
        </p>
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
                Qualification
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                GPA
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Institution
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Qualification Status
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Actions
              </th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr v-for="record in records" :key="record.id" class="hover:bg-gray-50">
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="flex items-center">
                  <div class="flex-shrink-0 h-10 w-10">
                    <div
                      class="h-10 w-10 rounded-full bg-gray-300 flex items-center justify-center"
                    >
                      <span class="text-sm font-medium text-gray-700">
                        {{ getInitials(record.user?.first_name, record.user?.last_name) }}
                      </span>
                    </div>
                  </div>
                  <div class="ml-4">
                    <div class="text-sm font-medium text-gray-900">
                      {{ record.user?.first_name }} {{ record.user?.last_name }}
                    </div>
                    <div class="text-sm text-gray-500">
                      {{ record.user?.email }}
                    </div>
                  </div>
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm text-gray-900">
                  {{ record.qualification_type }}
                </div>
                <div class="text-sm text-gray-500">
                  {{ record.field_of_study }}
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm font-medium text-gray-900">
                  {{ record.gpa || 'N/A' }}
                </div>
                <div class="text-sm text-gray-500">
                  {{ record.grade_classification || 'N/A' }}
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm text-gray-900">
                  {{ record.institution_name }}
                </div>
                <div class="text-sm text-gray-500">
                  {{ record.year_of_completion }}
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  :class="getQualificationStatusBadgeClass(record.qualification_status)"
                  class="inline-flex px-2 py-1 text-xs font-semibold rounded-full"
                >
                  {{ getQualificationStatusDisplay(record.qualification_status) }}
                </span>
              </td>

              <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                <div class="flex items-center space-x-2">
                  <button
                    @click="checkQualifications(record)"
                    class="text-blue-600 hover:text-blue-900"
                  >
                    Check Qualifications
                  </button>
                  <button @click="autoVerify(record)" class="text-green-600 hover:text-green-900">
                    Auto Verify
                  </button>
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
  MagnifyingGlassIcon,
  CheckCircleIcon,
  XCircleIcon,
  AcademicCapIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'QualificationCheckingTab',
  components: {
    MagnifyingGlassIcon,
    CheckCircleIcon,
    XCircleIcon,
    AcademicCapIcon
  },
  props: {
    records: {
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
    }
  },
  emits: ['apply-filters', 'clear-filters', 'check-qualifications', 'auto-verify'],
  setup(props, { emit }) {
    const checkingCounts = computed(() => {
      const counts = { total_checked: 0, qualified: 0, not_qualified: 0 }
      props.records.forEach(record => {
        counts.total_checked++
        if (record.qualification_status === 'qualified') {
          counts.qualified++
        } else if (record.qualification_status === 'not_qualified') {
          counts.not_qualified++
        }
      })
      return counts
    })

    const getInitials = (firstName, lastName) => {
      return `${firstName?.charAt(0) || ''}${lastName?.charAt(0) || ''}`.toUpperCase()
    }

    const getQualificationStatusBadgeClass = status => {
      const classes = {
        qualified: 'bg-green-100 text-green-800',
        not_qualified: 'bg-red-100 text-red-800',
        pending: 'bg-yellow-100 text-yellow-800',
        under_review: 'bg-blue-100 text-blue-800'
      }
      return classes[status] || 'bg-gray-100 text-gray-800'
    }

    const getQualificationStatusDisplay = status => {
      const displays = {
        qualified: 'Qualified',
        not_qualified: 'Not Qualified',
        pending: 'Pending',
        under_review: 'Under Review'
      }
      return displays[status] || 'Pending'
    }

    const checkQualifications = record => {
      emit('check-qualifications', record)
    }

    const autoVerify = record => {
      emit('auto-verify', record)
    }

    return {
      checkingCounts,
      getInitials,
      getQualificationStatusBadgeClass,
      getQualificationStatusDisplay,
      checkQualifications,
      autoVerify
    }
  }
}
</script>
