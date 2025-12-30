<template>
  <div v-if="show" class="fixed inset-0 z-50 overflow-y-auto">
    <div
      class="flex items-end justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0"
    >
      <div class="fixed inset-0 transition-opacity" aria-hidden="true">
        <div class="absolute inset-0 bg-gray-500 opacity-75" @click="$emit('close')"></div>
      </div>

      <span class="hidden sm:inline-block sm:align-middle sm:h-screen" aria-hidden="true"
        >&#8203;</span
      >

      <div
        class="inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-2xl sm:w-full"
      >
        <form @submit.prevent="$emit('submit')">
          <div class="bg-white px-4 pt-5 pb-4 sm:p-6 sm:pb-4">
            <div class="sm:flex sm:items-start">
              <div class="mt-3 text-center sm:mt-0 sm:text-left w-full">
                <h3 class="text-lg leading-6 font-medium text-gray-900 mb-4">
                  {{ editing ? 'Edit Review' : 'Create New Review' }}
                </h3>

                <div class="space-y-4">
                  <!-- Application -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1"
                      >Application *</label
                    >
                    <select
                      v-model="formData.application_id"
                      required
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                    >
                      <option value="">Select Application</option>
                      <option
                        v-for="application in applications"
                        :key="application.id"
                        :value="application.id"
                      >
                        {{ application.application_number }} - {{ application.first_name }}
                        {{ application.last_name }}
                      </option>
                    </select>
                    <p v-if="errors.application_id" class="mt-1 text-sm text-red-600">
                      {{ errors.application_id[0] }}
                    </p>
                  </div>

                  <!-- Scores -->
                  <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Academic Score</label
                      >
                      <input
                        v-model="formData.academic_score"
                        type="number"
                        min="0"
                        max="100"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <p v-if="errors.academic_score" class="mt-1 text-sm text-red-600">
                        {{ errors.academic_score[0] }}
                      </p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Interview Score</label
                      >
                      <input
                        v-model="formData.interview_score"
                        type="number"
                        min="0"
                        max="100"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <p v-if="errors.interview_score" class="mt-1 text-sm text-red-600">
                        {{ errors.interview_score[0] }}
                      </p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Overall Score</label
                      >
                      <input
                        v-model="formData.overall_score"
                        type="number"
                        min="0"
                        max="100"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <p v-if="errors.overall_score" class="mt-1 text-sm text-red-600">
                        {{ errors.overall_score[0] }}
                      </p>
                    </div>
                  </div>

                  <!-- Recommendation -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1"
                      >Recommendation *</label
                    >
                    <select
                      v-model="formData.recommendation"
                      required
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                    >
                      <option value="">Select Recommendation</option>
                      <option value="accept">Accept</option>
                      <option value="reject">Reject</option>
                      <option value="waitlist">Waitlist</option>
                      <option value="conditional">Conditional Acceptance</option>
                    </select>
                    <p v-if="errors.recommendation" class="mt-1 text-sm text-red-600">
                      {{ errors.recommendation[0] }}
                    </p>
                  </div>

                  <!-- Comments -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1">Comments *</label>
                    <textarea
                      v-model="formData.comments"
                      required
                      rows="4"
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder="Enter your review comments..."
                    ></textarea>
                    <p v-if="errors.comments" class="mt-1 text-sm text-red-600">
                      {{ errors.comments[0] }}
                    </p>
                  </div>

                  <!-- Final Review -->
                  <div class="flex items-center">
                    <input
                      v-model="formData.is_final_review"
                      type="checkbox"
                      class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                    />
                    <label class="ml-2 block text-sm text-gray-900"> This is a final review </label>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="bg-gray-50 px-4 py-3 sm:px-6 sm:flex sm:flex-row-reverse">
            <button
              type="submit"
              :disabled="submitting"
              class="w-full inline-flex justify-center rounded-md border border-transparent shadow-sm px-4 py-2 bg-primary-600 text-base font-medium text-white hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 sm:ml-3 sm:w-auto sm:text-sm disabled:opacity-50"
            >
              {{ submitting ? 'Saving...' : editing ? 'Update' : 'Create' }}
            </button>
            <button
              type="button"
              @click="$emit('close')"
              class="mt-3 w-full inline-flex justify-center rounded-md border border-gray-300 shadow-sm px-4 py-2 bg-white text-base font-medium text-gray-700 hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 sm:mt-0 sm:ml-3 sm:w-auto sm:text-sm"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CreateReviewModal',
  props: {
    show: {
      type: Boolean,
      default: false
    },
    editing: {
      type: Object,
      default: null
    },
    formData: {
      type: Object,
      required: true
    },
    errors: {
      type: Object,
      default: () => ({})
    },
    submitting: {
      type: Boolean,
      default: false
    },
    applications: {
      type: Array,
      default: () => []
    }
  },
  emits: ['close', 'submit']
}
</script>
