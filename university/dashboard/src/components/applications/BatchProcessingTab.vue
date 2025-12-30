<template>
  <div>
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-lg font-medium text-gray-900">Batch Processing</h2>
      <button
        @click="$emit('create')"
        class="flex items-center px-4 py-2 text-sm font-medium text-white bg-primary-600 border border-transparent rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
      >
        <PlusIcon class="w-4 h-4 mr-2" />
        New Batch
      </button>
    </div>

    <!-- Filters -->
    <div class="mb-6 bg-gray-50 p-4 rounded-lg">
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Search</label>
          <input
            v-model="filters.search"
            type="text"
            placeholder="Search batches..."
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Batch Type</label>
          <select
            v-model="filters.batch_type"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Types</option>
            <option value="status_update">Status Update</option>
            <option value="communication">Communication</option>
            <option value="export">Export</option>
            <option value="import">Import</option>
            <option value="review_assignment">Review Assignment</option>
            <option value="deadline_extension">Deadline Extension</option>
            <option value="other">Other</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Status</label>
          <select
            v-model="filters.status"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Statuses</option>
            <option value="pending">Pending</option>
            <option value="processing">Processing</option>
            <option value="completed">Completed</option>
            <option value="failed">Failed</option>
            <option value="cancelled">Cancelled</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Created By</label>
          <input
            v-model="filters.created_by"
            type="text"
            placeholder="Creator name..."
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

        <div v-if="hasActiveFilters" class="text-sm text-gray-600">
          Showing {{ batches.length }} batches with active filters
        </div>
      </div>
    </div>

    <!-- Batches Table -->
    <div class="bg-white shadow overflow-hidden sm:rounded-md">
      <div v-if="loading" class="p-6 text-center">
        <div
          class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"
        ></div>
        <p class="mt-2 text-gray-600">Loading batches...</p>
      </div>

      <div v-else-if="batches.length === 0" class="p-6 text-center">
        <QueueListIcon class="mx-auto h-12 w-12 text-gray-400" />
        <h3 class="mt-2 text-sm font-medium text-gray-900">No batches found</h3>
        <p class="mt-1 text-sm text-gray-500">Get started by creating a new batch.</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Batch
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Type
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Applications
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Status
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Created By
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Created
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Actions
              </th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr v-for="batch in batches" :key="batch.id" class="hover:bg-gray-50">
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm font-medium text-gray-900">
                  {{ batch.name }}
                </div>
                <div class="text-sm text-gray-500">
                  {{ batch.description || 'No description' }}
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  class="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800"
                >
                  {{ getBatchTypeDisplay(batch.batch_type) }}
                </span>
              </td>

              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ batch.applications?.length || 0 }} applications
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  :class="getStatusBadgeClass(batch.status)"
                  class="inline-flex px-2 py-1 text-xs font-semibold rounded-full"
                >
                  {{ getStatusDisplay(batch.status) }}
                </span>
              </td>

              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ batch.created_by?.first_name }} {{ batch.created_by?.last_name }}
              </td>

              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ formatDate(batch.created_at) }}
              </td>

              <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                <div class="flex items-center space-x-2">
                  <button
                    v-if="batch.status === 'pending'"
                    @click="$emit('process', batch)"
                    class="text-green-600 hover:text-green-900"
                  >
                    Process
                  </button>
                  <button @click="$emit('delete', batch)" class="text-red-600 hover:text-red-900">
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
import { PlusIcon, QueueListIcon } from '@heroicons/vue/24/outline'

export default {
  name: 'BatchProcessingTab',
  components: {
    PlusIcon,
    QueueListIcon
  },
  props: {
    batches: {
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
  emits: ['apply-filters', 'clear-filters', 'create', 'process', 'delete'],
  setup(props) {
    const hasActiveFilters = computed(() => {
      return Object.values(props.filters).some(value => value !== '')
    })

    const getBatchTypeDisplay = type => {
      const displays = {
        status_update: 'Status Update',
        communication: 'Communication',
        export: 'Export',
        import: 'Import',
        review_assignment: 'Review Assignment',
        deadline_extension: 'Deadline Extension',
        other: 'Other'
      }
      return displays[type] || type
    }

    const getStatusBadgeClass = status => {
      const classes = {
        pending: 'bg-yellow-100 text-yellow-800',
        processing: 'bg-blue-100 text-blue-800',
        completed: 'bg-green-100 text-green-800',
        failed: 'bg-red-100 text-red-800',
        cancelled: 'bg-gray-100 text-gray-800'
      }
      return classes[status] || 'bg-gray-100 text-gray-800'
    }

    const getStatusDisplay = status => {
      const displays = {
        pending: 'Pending',
        processing: 'Processing',
        completed: 'Completed',
        failed: 'Failed',
        cancelled: 'Cancelled'
      }
      return displays[status] || status
    }

    const formatDate = dateString => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString()
    }

    return {
      hasActiveFilters,
      getBatchTypeDisplay,
      getStatusBadgeClass,
      getStatusDisplay,
      formatDate
    }
  }
}
</script>
