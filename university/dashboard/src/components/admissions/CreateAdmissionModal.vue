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
                  {{ editing ? 'Edit Admission' : 'Create New Admission' }}
                </h3>

                <div class="space-y-4">
                  <!-- Program Intake -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1"
                      >Program Intake *</label
                    >
                    <select
                      v-model="formData.program_intake_id"
                      required
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                    >
                      <option value="">Select Program Intake</option>
                      <option v-for="intake in programIntakes" :key="intake.id" :value="intake.id">
                        {{ intake.program?.name }} - {{ intake.intake?.name }}
                      </option>
                    </select>
                    <p v-if="errors.program_intake_id" class="mt-1 text-sm text-red-600">
                      {{ errors.program_intake_id[0] }}
                    </p>
                  </div>

                  <!-- Application -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1">Application</label>
                    <select
                      v-model="formData.application_id"
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                    >
                      <option value="">Select Application (Optional)</option>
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

                  <!-- User -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1">User *</label>
                    <input
                      v-model="formData.user_id"
                      type="text"
                      required
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder="User ID"
                    />
                    <p v-if="errors.user_id" class="mt-1 text-sm text-red-600">
                      {{ errors.user_id[0] }}
                    </p>
                  </div>

                  <!-- Student -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1">Student</label>
                    <input
                      v-model="formData.student_id"
                      type="text"
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder="Student ID (Optional)"
                    />
                    <p v-if="errors.student_id" class="mt-1 text-sm text-red-600">
                      {{ errors.student_id[0] }}
                    </p>
                  </div>

                  <!-- Admission Status -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1"
                      >Admission Status *</label
                    >
                    <select
                      v-model="formData.admission_status"
                      required
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                    >
                      <option value="pending">Pending</option>
                      <option value="accepted">Accepted</option>
                      <option value="confirmed">Confirmed</option>
                      <option value="enrolled">Enrolled</option>
                      <option value="deferred">Deferred</option>
                      <option value="withdrawn">Withdrawn</option>
                      <option value="rejected">Rejected</option>
                    </select>
                    <p v-if="errors.admission_status" class="mt-1 text-sm text-red-600">
                      {{ errors.admission_status[0] }}
                    </p>
                  </div>

                  <!-- Dates -->
                  <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Admission Date</label
                      >
                      <input
                        v-model="formData.admission_date"
                        type="datetime-local"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <p v-if="errors.admission_date" class="mt-1 text-sm text-red-600">
                        {{ errors.admission_date[0] }}
                      </p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Confirmation Date</label
                      >
                      <input
                        v-model="formData.confirmation_date"
                        type="datetime-local"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <p v-if="errors.confirmation_date" class="mt-1 text-sm text-red-600">
                        {{ errors.confirmation_date[0] }}
                      </p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Enrollment Date</label
                      >
                      <input
                        v-model="formData.enrollment_date"
                        type="datetime-local"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <p v-if="errors.enrollment_date" class="mt-1 text-sm text-red-600">
                        {{ errors.enrollment_date[0] }}
                      </p>
                    </div>
                  </div>

                  <!-- Confirmation Fee -->
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Confirmation Fee Amount</label
                      >
                      <input
                        v-model="formData.confirmation_fee_amount"
                        type="number"
                        step="0.01"
                        min="0"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                        placeholder="50000.00"
                      />
                      <p v-if="errors.confirmation_fee_amount" class="mt-1 text-sm text-red-600">
                        {{ errors.confirmation_fee_amount[0] }}
                      </p>
                    </div>

                    <div class="flex items-center">
                      <input
                        v-model="formData.confirmation_fee_paid"
                        type="checkbox"
                        class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                      />
                      <label class="ml-2 block text-sm text-gray-900">
                        Confirmation fee paid
                      </label>
                    </div>
                  </div>

                  <!-- Payment Details -->
                  <div
                    v-if="formData.confirmation_fee_paid"
                    class="grid grid-cols-1 md:grid-cols-2 gap-4"
                  >
                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Payment Date</label
                      >
                      <input
                        v-model="formData.confirmation_fee_payment_date"
                        type="datetime-local"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <p
                        v-if="errors.confirmation_fee_payment_date"
                        class="mt-1 text-sm text-red-600"
                      >
                        {{ errors.confirmation_fee_payment_date[0] }}
                      </p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Payment Method</label
                      >
                      <select
                        v-model="formData.confirmation_fee_payment_method"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      >
                        <option value="">Select Payment Method</option>
                        <option value="cash">Cash</option>
                        <option value="bank_transfer">Bank Transfer</option>
                        <option value="mobile_money">Mobile Money</option>
                        <option value="card">Card Payment</option>
                      </select>
                      <p
                        v-if="errors.confirmation_fee_payment_method"
                        class="mt-1 text-sm text-red-600"
                      >
                        {{ errors.confirmation_fee_payment_method[0] }}
                      </p>
                    </div>
                  </div>

                  <div v-if="formData.confirmation_fee_paid">
                    <label class="block text-sm font-medium text-gray-700 mb-1"
                      >Payment Reference</label
                    >
                    <input
                      v-model="formData.confirmation_fee_reference"
                      type="text"
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder="Payment reference number"
                    />
                    <p v-if="errors.confirmation_fee_reference" class="mt-1 text-sm text-red-600">
                      {{ errors.confirmation_fee_reference[0] }}
                    </p>
                  </div>

                  <!-- Notes -->
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1">Notes</label>
                    <textarea
                      v-model="formData.notes"
                      rows="3"
                      class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder="Additional notes..."
                    ></textarea>
                    <p v-if="errors.notes" class="mt-1 text-sm text-red-600">
                      {{ errors.notes[0] }}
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
  name: 'CreateAdmissionModal',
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
    programIntakes: {
      type: Array,
      default: () => []
    },
    applications: {
      type: Array,
      default: () => []
    }
  },
  emits: ['close', 'submit']
}
</script>
