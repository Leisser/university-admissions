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
                  {{ editing ? 'Edit Academic Record' : 'Create New Academic Record' }}
                </h3>

                <div class="space-y-4">
                  <!-- User -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1">User *</label>
                    <select
                      v-model="formData.user_id"
                      required
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                    >
                      <option value="">Select User</option>
                      <option v-for="user in users" :key="user.id" :value="user.id">
                        {{ user.first_name }} {{ user.last_name }} ({{ user.email }})
                      </option>
                    </select>
                    <p v-if="errors.user_id" class="mt-1 text-sm text-red-600">
                      {{ errors.user_id[0] }}
                    </p>
                  </div>

                  <!-- Institution Information -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1"
                      >Institution Name *</label
                    >
                    <input
                      v-model="formData.institution_name"
                      type="text"
                      required
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder="Enter institution name"
                    />
                    <p v-if="errors.institution_name" class="mt-1 text-sm text-red-600">
                      {{ errors.institution_name[0] }}
                    </p>
                  </div>

                  <!-- Qualification Details -->
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Qualification Type *</label
                      >
                      <select
                        v-model="formData.qualification_type"
                        required
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      >
                        <option value="">Select Type</option>
                        <option value="certificate">Certificate</option>
                        <option value="diploma">Diploma</option>
                        <option value="bachelor">Bachelor's Degree</option>
                        <option value="master">Master's Degree</option>
                        <option value="phd">PhD</option>
                      </select>
                      <p v-if="errors.qualification_type" class="mt-1 text-sm text-red-600">
                        {{ errors.qualification_type[0] }}
                      </p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Field of Study *</label
                      >
                      <input
                        v-model="formData.field_of_study"
                        type="text"
                        required
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                        placeholder="Enter field of study"
                      />
                      <p v-if="errors.field_of_study" class="mt-1 text-sm text-red-600">
                        {{ errors.field_of_study[0] }}
                      </p>
                    </div>
                  </div>

                  <!-- Academic Performance -->
                  <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Year of Completion</label
                      >
                      <input
                        v-model="formData.year_of_completion"
                        type="number"
                        min="1900"
                        :max="new Date().getFullYear()"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                        placeholder="2023"
                      />
                      <p v-if="errors.year_of_completion" class="mt-1 text-sm text-red-600">
                        {{ errors.year_of_completion[0] }}
                      </p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1">GPA</label>
                      <input
                        v-model="formData.gpa"
                        type="number"
                        step="0.01"
                        min="0"
                        max="4"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                        placeholder="3.5"
                      />
                      <p v-if="errors.gpa" class="mt-1 text-sm text-red-600">{{ errors.gpa[0] }}</p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Grade Classification</label
                      >
                      <select
                        v-model="formData.grade_classification"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      >
                        <option value="">Select Classification</option>
                        <option value="first_class">First Class</option>
                        <option value="second_class_upper">Second Class Upper</option>
                        <option value="second_class_lower">Second Class Lower</option>
                        <option value="third_class">Third Class</option>
                        <option value="pass">Pass</option>
                        <option value="distinction">Distinction</option>
                        <option value="credit">Credit</option>
                        <option value="merit">Merit</option>
                      </select>
                      <p v-if="errors.grade_classification" class="mt-1 text-sm text-red-600">
                        {{ errors.grade_classification[0] }}
                      </p>
                    </div>
                  </div>

                  <!-- File Uploads -->
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Transcript File</label
                      >
                      <input
                        @change="handleTranscriptFile"
                        type="file"
                        accept=".pdf,.doc,.docx"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <p v-if="errors.transcript_file" class="mt-1 text-sm text-red-600">
                        {{ errors.transcript_file[0] }}
                      </p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Certificate File</label
                      >
                      <input
                        @change="handleCertificateFile"
                        type="file"
                        accept=".pdf,.doc,.docx"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <p v-if="errors.certificate_file" class="mt-1 text-sm text-red-600">
                        {{ errors.certificate_file[0] }}
                      </p>
                    </div>
                  </div>

                  <!-- Verification -->
                  <div class="flex items-center">
                    <input
                      v-model="formData.is_verified"
                      type="checkbox"
                      class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                    />
                    <label class="ml-2 block text-sm text-gray-900">
                      This record is verified
                    </label>
                  </div>

                  <!-- Verification Details -->
                  <div v-if="formData.is_verified" class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Verified By</label
                      >
                      <input
                        v-model="formData.verified_by"
                        type="text"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                        placeholder="Verifier name"
                      />
                      <p v-if="errors.verified_by" class="mt-1 text-sm text-red-600">
                        {{ errors.verified_by[0] }}
                      </p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Verified At</label
                      >
                      <input
                        v-model="formData.verified_at"
                        type="datetime-local"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <p v-if="errors.verified_at" class="mt-1 text-sm text-red-600">
                        {{ errors.verified_at[0] }}
                      </p>
                    </div>
                  </div>

                  <!-- Verification Notes -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1"
                      >Verification Notes</label
                    >
                    <textarea
                      v-model="formData.verification_notes"
                      rows="3"
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder="Additional verification notes..."
                    ></textarea>
                    <p v-if="errors.verification_notes" class="mt-1 text-sm text-red-600">
                      {{ errors.verification_notes[0] }}
                    </p>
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
  name: 'CreateAcademicRecordModal',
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
    users: {
      type: Array,
      default: () => []
    }
  },
  emits: ['close', 'submit'],
  setup(props, { emit }) {
    const handleTranscriptFile = event => {
      const file = event.target.files[0]
      if (file) {
        props.formData.transcript_file = file
      }
    }

    const handleCertificateFile = event => {
      const file = event.target.files[0]
      if (file) {
        props.formData.certificate_file = file
      }
    }

    return {
      handleTranscriptFile,
      handleCertificateFile
    }
  }
}
</script>
