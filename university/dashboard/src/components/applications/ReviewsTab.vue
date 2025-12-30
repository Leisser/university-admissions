<template>
  <div>
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-lg font-medium text-gray-900">Application Reviews</h2>
      <button
        @click="$emit('create')"
        class="flex items-center px-4 py-2 text-sm font-medium text-white bg-primary-600 border border-transparent rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
      >
        <PlusIcon class="w-4 h-4 mr-2" />
        New Review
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
            placeholder="Search reviews..."
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Recommendation</label>
          <select
            v-model="filters.recommendation"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Recommendations</option>
            <option value="accept">Accept</option>
            <option value="reject">Reject</option>
            <option value="waitlist">Waitlist</option>
            <option value="conditional">Conditional</option>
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

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Date To</label>
          <input
            v-model="filters.date_to"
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

        <div v-if="hasActiveFilters" class="text-sm text-gray-600">
          Showing {{ reviews.length }} reviews with active filters
        </div>
      </div>
    </div>

    <!-- Reviews Table -->
    <div class="bg-white shadow overflow-hidden sm:rounded-md">
      <div v-if="loading" class="p-6 text-center">
        <div
          class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"
        ></div>
        <p class="mt-2 text-gray-600">Loading reviews...</p>
      </div>

      <div v-else-if="reviews.length === 0" class="p-6 text-center">
        <ClipboardDocumentListIcon class="mx-auto h-12 w-12 text-gray-400" />
        <h3 class="mt-2 text-sm font-medium text-gray-900">No reviews found</h3>
        <p class="mt-1 text-sm text-gray-500">Get started by creating a new review.</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Application
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Reviewer
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Scores
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Recommendation
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Review Date
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Actions
              </th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr v-for="review in reviews" :key="review.id" class="hover:bg-gray-50">
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm font-medium text-gray-900">
                  {{ review.application?.application_number || 'N/A' }}
                </div>
                <div class="text-sm text-gray-500">
                  {{ review.application?.first_name }} {{ review.application?.last_name }}
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm text-gray-900">
                  {{ review.reviewer?.first_name }} {{ review.reviewer?.last_name }}
                </div>
                <div class="text-sm text-gray-500">
                  {{ review.reviewer?.email }}
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm text-gray-900">
                  <div v-if="review.academic_score !== null">
                    Academic: {{ review.academic_score }}/100
                  </div>
                  <div v-if="review.interview_score !== null">
                    Interview: {{ review.interview_score }}/100
                  </div>
                  <div v-if="review.overall_score !== null" class="font-medium">
                    Overall: {{ review.overall_score }}/100
                  </div>
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  :class="getRecommendationBadgeClass(review.recommendation)"
                  class="inline-flex px-2 py-1 text-xs font-semibold rounded-full"
                >
                  {{ getRecommendationDisplay(review.recommendation) }}
                </span>
                <div v-if="review.is_final_review" class="mt-1">
                  <span
                    class="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800"
                  >
                    Final Review
                  </span>
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ formatDate(review.review_date) }}
              </td>

              <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                <div class="flex items-center space-x-2">
                  <button
                    @click="$emit('edit', review)"
                    class="text-primary-600 hover:text-primary-900"
                  >
                    Edit
                  </button>
                  <button @click="$emit('delete', review)" class="text-red-600 hover:text-red-900">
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
import { PlusIcon, ClipboardDocumentListIcon } from '@heroicons/vue/24/outline'

export default {
  name: 'ReviewsTab',
  components: {
    PlusIcon,
    ClipboardDocumentListIcon
  },
  props: {
    reviews: {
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
  emits: ['apply-filters', 'clear-filters', 'edit', 'delete', 'create'],
  setup(props) {
    const hasActiveFilters = computed(() => {
      return Object.values(props.filters).some(value => value !== '')
    })

    const getRecommendationBadgeClass = recommendation => {
      const classes = {
        accept: 'bg-green-100 text-green-800',
        reject: 'bg-red-100 text-red-800',
        waitlist: 'bg-yellow-100 text-yellow-800',
        conditional: 'bg-blue-100 text-blue-800'
      }
      return classes[recommendation] || 'bg-gray-100 text-gray-800'
    }

    const getRecommendationDisplay = recommendation => {
      const displays = {
        accept: 'Accept',
        reject: 'Reject',
        waitlist: 'Waitlist',
        conditional: 'Conditional'
      }
      return displays[recommendation] || recommendation
    }

    const formatDate = dateString => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString()
    }

    return {
      hasActiveFilters,
      getRecommendationBadgeClass,
      getRecommendationDisplay,
      formatDate
    }
  }
}
</script>
