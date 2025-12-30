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
        class="inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-4xl sm:w-full"
      >
        <form @submit.prevent="$emit('submit')">
          <div class="bg-white px-4 pt-5 pb-4 sm:p-6 sm:pb-4">
            <div class="sm:flex sm:items-start">
              <div class="mt-3 text-center sm:mt-0 sm:text-left w-full">
                <h3 class="text-lg leading-6 font-medium text-gray-900 mb-4">Create New Batch</h3>

                <div class="space-y-4">
                  <!-- Basic Information -->
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Batch Name *</label
                      >
                      <input
                        v-model="formData.name"
                        type="text"
                        required
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                        placeholder="Enter batch name"
                      />
                      <p v-if="errors.name" class="mt-1 text-sm text-red-600">
                        {{ errors.name[0] }}
                      </p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Batch Type *</label
                      >
                      <select
                        v-model="formData.batch_type"
                        required
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      >
                        <option value="">Select Batch Type</option>
                        <option value="status_update">Status Update</option>
                        <option value="communication">Communication</option>
                        <option value="export">Export</option>
                        <option value="import">Import</option>
                        <option value="review_assignment">Review Assignment</option>
                        <option value="deadline_extension">Deadline Extension</option>
                        <option value="other">Other</option>
                      </select>
                      <p v-if="errors.batch_type" class="mt-1 text-sm text-red-600">
                        {{ errors.batch_type[0] }}
                      </p>
                    </div>
                  </div>

                  <!-- Description -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1">Description</label>
                    <textarea
                      v-model="formData.description"
                      rows="3"
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder="Enter batch description"
                    ></textarea>
                    <p v-if="errors.description" class="mt-1 text-sm text-red-600">
                      {{ errors.description[0] }}
                    </p>
                  </div>

                  <!-- Applications Selection -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1"
                      >Select Applications *</label
                    >
                    <div class="border border-gray-300 rounded-md max-h-64 overflow-y-auto">
                      <div class="p-3">
                        <div class="flex items-center mb-2">
                          <input
                            v-model="selectAll"
                            type="checkbox"
                            @change="toggleSelectAll"
                            class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                          />
                          <label class="ml-2 text-sm font-medium text-gray-900">Select All</label>
                        </div>
                        <div class="space-y-2">
                          <div
                            v-for="application in applications"
                            :key="application.id"
                            class="flex items-center"
                          >
                            <input
                              v-model="formData.application_ids"
                              :value="application.id"
                              type="checkbox"
                              class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                            />
                            <label class="ml-2 text-sm text-gray-900">
                              {{ application.application_number }} - {{ application.first_name }}
                              {{ application.last_name }}
                              <span class="text-gray-500">({{ application.program?.name }})</span>
                            </label>
                          </div>
                        </div>
                      </div>
                    </div>
                    <p v-if="errors.application_ids" class="mt-1 text-sm text-red-600">
                      {{ errors.application_ids[0] }}
                    </p>
                    <p class="mt-1 text-sm text-gray-500">
                      Selected {{ formData.application_ids.length }} applications
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="bg-gray-50 px-4 py-3 sm:px-6 sm:flex sm:flex-row-reverse">
            <button
              type="submit"
              :disabled="submitting || formData.application_ids.length === 0"
              class="w-full inline-flex justify-center rounded-md border border-transparent shadow-sm px-4 py-2 bg-primary-600 text-base font-medium text-white hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 sm:ml-3 sm:w-auto sm:text-sm disabled:opacity-50"
            >
              {{ submitting ? 'Creating...' : 'Create Batch' }}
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
import { computed } from 'vue'

export default {
  name: 'CreateBatchModal',
  props: {
    show: {
      type: Boolean,
      default: false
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
  emits: ['close', 'submit'],
  setup(props) {
    const selectAll = computed({
      get: () =>
        props.formData.application_ids.length === props.applications.length &&
        props.applications.length > 0,
      set: value => {
        if (value) {
          props.formData.application_ids = props.applications.map(app => app.id)
        } else {
          props.formData.application_ids = []
        }
      }
    })

    const toggleSelectAll = () => {
      if (selectAll.value) {
        props.formData.application_ids = []
      } else {
        props.formData.application_ids = props.applications.map(app => app.id)
      }
    }

    return {
      selectAll,
      toggleSelectAll
    }
  }
}
</script>
