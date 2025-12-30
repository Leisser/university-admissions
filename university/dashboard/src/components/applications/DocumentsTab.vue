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
            placeholder="Search documents..."
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Document Type</label>
          <select
            v-model="filters.document_type"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Types</option>
            <option value="transcript">Academic Transcript</option>
            <option value="certificate">Academic Certificate</option>
            <option value="passport">Passport Copy</option>
            <option value="photo">Passport Photo</option>
            <option value="recommendation">Recommendation Letter</option>
            <option value="personal_statement">Personal Statement</option>
            <option value="medical_report">Medical Report</option>
            <option value="financial_statement">Financial Statement</option>
            <option value="other">Other</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Verification Status</label>
          <select
            v-model="filters.is_verified"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Statuses</option>
            <option value="true">Verified</option>
            <option value="false">Not Verified</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Application</label>
          <input
            v-model="filters.application"
            type="text"
            placeholder="Application number..."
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
          Showing {{ documents.length }} documents with active filters
        </div>
      </div>
    </div>

    <!-- Documents Table -->
    <div class="bg-white shadow overflow-hidden sm:rounded-md">
      <div v-if="loading" class="p-6 text-center">
        <div
          class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"
        ></div>
        <p class="mt-2 text-gray-600">Loading documents...</p>
      </div>

      <div v-else-if="documents.length === 0" class="p-6 text-center">
        <DocumentIcon class="mx-auto h-12 w-12 text-gray-400" />
        <h3 class="mt-2 text-sm font-medium text-gray-900">No documents found</h3>
        <p class="mt-1 text-sm text-gray-500">No documents match your current filters.</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Document
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Application
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Type
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Status
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Uploaded
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Actions
              </th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr v-for="document in documents" :key="document.id" class="hover:bg-gray-50">
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="flex items-center">
                  <div class="flex-shrink-0 h-10 w-10">
                    <div class="h-10 w-10 rounded-lg bg-gray-100 flex items-center justify-center">
                      <DocumentIcon class="h-6 w-6 text-gray-400" />
                    </div>
                  </div>
                  <div class="ml-4">
                    <div class="text-sm font-medium text-gray-900">
                      {{ document.file_name || 'Document' }}
                    </div>
                    <div class="text-sm text-gray-500">
                      {{ document.description || 'No description' }}
                    </div>
                  </div>
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm text-gray-900">
                  {{ document.application?.application_number || 'N/A' }}
                </div>
                <div class="text-sm text-gray-500">
                  {{ document.application?.first_name }} {{ document.application?.last_name }}
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  class="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800"
                >
                  {{ getDocumentTypeDisplay(document.document_type) }}
                </span>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <div class="flex flex-col space-y-1">
                  <span
                    :class="getVerificationBadgeClass(document.is_verified)"
                    class="inline-flex px-2 py-1 text-xs font-semibold rounded-full"
                  >
                    {{ document.is_verified ? 'Verified' : 'Not Verified' }}
                  </span>
                  <div v-if="document.verified_by" class="text-xs text-gray-500">
                    by {{ document.verified_by?.first_name }} {{ document.verified_by?.last_name }}
                  </div>
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ formatDate(document.uploaded_at) }}
              </td>

              <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                <div class="flex items-center space-x-2">
                  <button
                    @click="$emit('download', document)"
                    class="text-primary-600 hover:text-primary-900"
                  >
                    Download
                  </button>
                  <button
                    v-if="!document.is_verified"
                    @click="$emit('verify', document)"
                    class="text-green-600 hover:text-green-900"
                  >
                    Verify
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
import { DocumentIcon } from '@heroicons/vue/24/outline'

export default {
  name: 'DocumentsTab',
  components: {
    DocumentIcon
  },
  props: {
    documents: {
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
  emits: ['apply-filters', 'clear-filters', 'verify', 'download'],
  setup(props) {
    const hasActiveFilters = computed(() => {
      return Object.values(props.filters).some(value => value !== '')
    })

    const getDocumentTypeDisplay = type => {
      const displays = {
        transcript: 'Academic Transcript',
        certificate: 'Academic Certificate',
        passport: 'Passport Copy',
        photo: 'Passport Photo',
        recommendation: 'Recommendation Letter',
        personal_statement: 'Personal Statement',
        medical_report: 'Medical Report',
        financial_statement: 'Financial Statement',
        other: 'Other'
      }
      return displays[type] || type
    }

    const getVerificationBadgeClass = isVerified => {
      return isVerified ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
    }

    const formatDate = dateString => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString()
    }

    return {
      hasActiveFilters,
      getDocumentTypeDisplay,
      getVerificationBadgeClass,
      formatDate
    }
  }
}
</script>
