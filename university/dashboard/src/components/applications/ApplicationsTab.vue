<template>
  <div>
    <!-- Filters -->
    <div class="mb-6 bg-gray-50 p-4 rounded-lg">
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Search</label>
          <input
            v-model="filters.search"
            type="text"
            placeholder="Search applications..."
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
            <option value="draft">Draft</option>
            <option value="submitted">Submitted</option>
            <option value="under_review">Under Review</option>
            <option value="shortlisted">Shortlisted</option>
            <option value="accepted">Accepted</option>
            <option value="rejected">Rejected</option>
            <option value="waitlisted">Waitlisted</option>
            <option value="withdrawn">Withdrawn</option>
          </select>
        </div>
        
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Program</label>
          <select
            v-model="filters.program"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Programs</option>
            <option v-for="program in programs" :key="program.id" :value="program.id">
              {{ program.name }}
            </option>
          </select>
        </div>
        
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Intake</label>
          <select
            v-model="filters.intake"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Intakes</option>
            <option v-for="intake in intakes" :key="intake.id" :value="intake.id">
              {{ intake.name }}
            </option>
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
        
        <div v-if="hasActiveFilters" class="text-sm text-gray-600">
          Showing {{ applications.length }} applications with active filters
        </div>
      </div>
    </div>

    <!-- Applications Table -->
    <div class="bg-white shadow overflow-hidden sm:rounded-md">
      <div v-if="loading" class="p-6 text-center">
        <div class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
        <p class="mt-2 text-gray-600">Loading applications...</p>
      </div>
      
      <div v-else-if="applications.length === 0" class="p-6 text-center">
        <DocumentTextIcon class="mx-auto h-12 w-12 text-gray-400" />
        <h3 class="mt-2 text-sm font-medium text-gray-900">No applications found</h3>
        <p class="mt-1 text-sm text-gray-500">Applications are created through the student portal.</p>
      </div>
      
      <div v-else class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Application
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Applicant
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Program
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Status
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Submitted
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr v-for="application in applications" :key="application.id" class="hover:bg-gray-50">
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm font-medium text-gray-900">
                  {{ application.application_number }}
                </div>
                <div class="text-sm text-gray-500">
                  {{ application.intake?.name || 'N/A' }}
                </div>
              </td>
              
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="flex items-center">
                  <div class="flex-shrink-0 h-10 w-10">
                    <div class="h-10 w-10 rounded-full bg-gray-300 flex items-center justify-center">
                      <span class="text-sm font-medium text-gray-700">
                        {{ getInitials(application.first_name, application.last_name) }}
                      </span>
                    </div>
                  </div>
                  <div class="ml-4">
                    <div class="text-sm font-medium text-gray-900">
                      {{ application.first_name }} {{ application.last_name }}
                    </div>
                    <div class="text-sm text-gray-500">
                      {{ application.email }}
                    </div>
                  </div>
                </div>
              </td>
              
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm text-gray-900">
                  {{ application.program?.name || 'N/A' }}
                </div>
                <div class="text-sm text-gray-500">
                  {{ application.program?.degree_type || 'N/A' }}
                </div>
              </td>
              
              <td class="px-6 py-4 whitespace-nowrap">
                <span :class="getStatusBadgeClass(application.status)" class="inline-flex px-2 py-1 text-xs font-semibold rounded-full">
                  {{ getStatusDisplay(application.status) }}
                </span>
              </td>
              
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ formatDate(application.submission_date) }}
              </td>
              
              <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                <div class="flex items-center space-x-2">
                  <button
                    @click="$emit('edit', application)"
                    class="text-primary-600 hover:text-primary-900"
                  >
                    Edit
                  </button>
                  
                  <div v-if="application.status === 'draft'" class="flex items-center space-x-1">
                    <button
                      @click="$emit('submit', application)"
                      class="text-green-600 hover:text-green-900"
                    >
                      Submit
                    </button>
                  </div>
                  
                  <div v-if="application.status === 'under_review'" class="flex items-center space-x-1">
                    <button
                      @click="$emit('approve', application)"
                      class="text-green-600 hover:text-green-900"
                    >
                      Approve
                    </button>
                    <button
                      @click="$emit('reject', application)"
                      class="text-red-600 hover:text-red-900"
                    >
                      Reject
                    </button>
                  </div>
                  
                  <button
                    @click="$emit('delete', application)"
                    class="text-red-600 hover:text-red-900"
                  >
                    Delete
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
import { DocumentTextIcon } from '@heroicons/vue/24/outline'

export default {
  name: 'ApplicationsTab',
  components: {
    DocumentTextIcon
  },
  props: {
    applications: {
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
    programs: {
      type: Array,
      default: () => []
    },
    intakes: {
      type: Array,
      default: () => []
    }
  },
  emits: [
    'apply-filters',
    'clear-filters',
    'edit',
    'delete',
    'submit',
    'approve',
    'reject'
  ],
  setup(props) {
    const hasActiveFilters = computed(() => {
      return Object.values(props.filters).some(value => value !== '')
    })
    
    const getInitials = (firstName, lastName) => {
      return `${firstName?.charAt(0) || ''}${lastName?.charAt(0) || ''}`.toUpperCase()
    }
    
    const getStatusBadgeClass = (status) => {
      const classes = {
        draft: 'bg-gray-100 text-gray-800',
        submitted: 'bg-blue-100 text-blue-800',
        under_review: 'bg-yellow-100 text-yellow-800',
        shortlisted: 'bg-purple-100 text-purple-800',
        accepted: 'bg-green-100 text-green-800',
        rejected: 'bg-red-100 text-red-800',
        waitlisted: 'bg-orange-100 text-orange-800',
        withdrawn: 'bg-gray-100 text-gray-800'
      }
      return classes[status] || 'bg-gray-100 text-gray-800'
    }
    
    const getStatusDisplay = (status) => {
      const displays = {
        draft: 'Draft',
        submitted: 'Submitted',
        under_review: 'Under Review',
        shortlisted: 'Shortlisted',
        accepted: 'Accepted',
        rejected: 'Rejected',
        waitlisted: 'Waitlisted',
        withdrawn: 'Withdrawn'
      }
      return displays[status] || status
    }
    
    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString()
    }
    
    return {
      hasActiveFilters,
      getInitials,
      getStatusBadgeClass,
      getStatusDisplay,
      formatDate
    }
  }
}
</script>
