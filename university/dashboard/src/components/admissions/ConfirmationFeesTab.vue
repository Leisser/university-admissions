<template>
  <div>
    <!-- Fee Summary -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
      <div class="bg-white p-4 rounded-lg shadow">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center">
              <CurrencyDollarIcon class="w-5 h-5 text-green-600" />
            </div>
          </div>
          <div class="ml-3">
            <p class="text-sm font-medium text-gray-500">Total Fees</p>
            <p class="text-lg font-semibold text-gray-900">UGX {{ formatCurrency(totalFees) }}</p>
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
            <p class="text-sm font-medium text-gray-500">Paid Fees</p>
            <p class="text-lg font-semibold text-gray-900">UGX {{ formatCurrency(paidFees) }}</p>
          </div>
        </div>
      </div>

      <div class="bg-white p-4 rounded-lg shadow">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-red-100 rounded-full flex items-center justify-center">
              <ExclamationTriangleIcon class="w-5 h-5 text-red-600" />
            </div>
          </div>
          <div class="ml-3">
            <p class="text-sm font-medium text-gray-500">Outstanding</p>
            <p class="text-lg font-semibold text-gray-900">
              UGX {{ formatCurrency(outstandingFees) }}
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
            placeholder="Search admissions..."
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Payment Status</label>
          <select
            v-model="filters.payment_status"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Statuses</option>
            <option value="paid">Paid</option>
            <option value="unpaid">Unpaid</option>
            <option value="partial">Partial</option>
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

    <!-- Confirmation Fees Table -->
    <div class="bg-white shadow overflow-hidden sm:rounded-md">
      <div v-if="loading" class="p-6 text-center">
        <div
          class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"
        ></div>
        <p class="mt-2 text-gray-600">Loading confirmation fees...</p>
      </div>

      <div v-else-if="admissions.length === 0" class="p-6 text-center">
        <CurrencyDollarIcon class="mx-auto h-12 w-12 text-gray-400" />
        <h3 class="mt-2 text-sm font-medium text-gray-900">No confirmation fees found</h3>
        <p class="mt-1 text-sm text-gray-500">No confirmation fees match your current filters.</p>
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
                Fee Amount
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Payment Status
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Payment Date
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
                <div class="text-sm font-medium text-gray-900">
                  UGX {{ formatCurrency(admission.confirmation_fee_amount) }}
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  :class="getPaymentStatusBadgeClass(admission.confirmation_fee_paid)"
                  class="inline-flex px-2 py-1 text-xs font-semibold rounded-full"
                >
                  {{ admission.confirmation_fee_paid ? 'Paid' : 'Unpaid' }}
                </span>
                <div
                  v-if="admission.confirmation_fee_payment_method"
                  class="text-xs text-gray-500 mt-1"
                >
                  {{ admission.confirmation_fee_payment_method }}
                </div>
              </td>

              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ formatDate(admission.confirmation_fee_payment_date) }}
              </td>

              <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                <div class="flex items-center space-x-2">
                  <button
                    v-if="!admission.confirmation_fee_paid"
                    @click="showPaymentModal(admission)"
                    class="text-green-600 hover:text-green-900"
                  >
                    Process Payment
                  </button>
                  <button
                    @click="$emit('generate-invoice', admission)"
                    class="text-blue-600 hover:text-blue-900"
                  >
                    Generate Invoice
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Payment Modal -->
    <div v-if="showPaymentModalFlag" class="fixed inset-0 z-50 overflow-y-auto">
      <div
        class="flex items-end justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0"
      >
        <div class="fixed inset-0 transition-opacity" aria-hidden="true">
          <div class="absolute inset-0 bg-gray-500 opacity-75" @click="closePaymentModal"></div>
        </div>

        <span class="hidden sm:inline-block sm:align-middle sm:h-screen" aria-hidden="true"
          >&#8203;</span
        >

        <div
          class="inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-lg sm:w-full"
        >
          <form @submit.prevent="processPayment">
            <div class="bg-white px-4 pt-5 pb-4 sm:p-6 sm:pb-4">
              <div class="sm:flex sm:items-start">
                <div class="mt-3 text-center sm:mt-0 sm:text-left w-full">
                  <h3 class="text-lg leading-6 font-medium text-gray-900 mb-4">
                    Process Confirmation Payment
                  </h3>

                  <div class="space-y-4">
                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1">Student</label>
                      <p class="text-sm text-gray-900">
                        {{ selectedAdmission?.user?.first_name }}
                        {{ selectedAdmission?.user?.last_name }}
                      </p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1">Fee Amount</label>
                      <p class="text-sm text-gray-900">
                        UGX {{ formatCurrency(selectedAdmission?.confirmation_fee_amount) }}
                      </p>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Payment Method *</label
                      >
                      <select
                        v-model="paymentForm.method"
                        required
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      >
                        <option value="">Select Payment Method</option>
                        <option value="cash">Cash</option>
                        <option value="bank_transfer">Bank Transfer</option>
                        <option value="mobile_money">Mobile Money</option>
                        <option value="card">Card Payment</option>
                      </select>
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Reference Number</label
                      >
                      <input
                        v-model="paymentForm.reference"
                        type="text"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                        placeholder="Enter payment reference"
                      />
                    </div>

                    <div>
                      <label class="block text-sm font-medium text-gray-700 mb-1"
                        >Payment Date</label
                      >
                      <input
                        v-model="paymentForm.date"
                        type="datetime-local"
                        required
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div class="bg-gray-50 px-4 py-3 sm:px-6 sm:flex sm:flex-row-reverse">
              <button
                type="submit"
                :disabled="processingPayment"
                class="w-full inline-flex justify-center rounded-md border border-transparent shadow-sm px-4 py-2 bg-primary-600 text-base font-medium text-white hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 sm:ml-3 sm:w-auto sm:text-sm disabled:opacity-50"
              >
                {{ processingPayment ? 'Processing...' : 'Process Payment' }}
              </button>
              <button
                type="button"
                @click="closePaymentModal"
                class="mt-3 w-full inline-flex justify-center rounded-md border border-gray-300 shadow-sm px-4 py-2 bg-white text-base font-medium text-gray-700 hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 sm:mt-0 sm:ml-3 sm:w-auto sm:text-sm"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, reactive } from 'vue'
import {
  CurrencyDollarIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'ConfirmationFeesTab',
  components: {
    CurrencyDollarIcon,
    CheckCircleIcon,
    ExclamationTriangleIcon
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
  emits: ['apply-filters', 'clear-filters', 'process-payment', 'generate-invoice'],
  setup(props, { emit }) {
    const showPaymentModalFlag = ref(false)
    const selectedAdmission = ref(null)
    const processingPayment = ref(false)

    const paymentForm = reactive({
      method: '',
      reference: '',
      date: ''
    })

    const totalFees = computed(() => {
      return props.admissions.reduce(
        (sum, admission) => sum + parseFloat(admission.confirmation_fee_amount || 0),
        0
      )
    })

    const paidFees = computed(() => {
      return props.admissions
        .filter(admission => admission.confirmation_fee_paid)
        .reduce((sum, admission) => sum + parseFloat(admission.confirmation_fee_amount || 0), 0)
    })

    const outstandingFees = computed(() => {
      return totalFees.value - paidFees.value
    })

    const getInitials = (firstName, lastName) => {
      return `${firstName?.charAt(0) || ''}${lastName?.charAt(0) || ''}`.toUpperCase()
    }

    const getPaymentStatusBadgeClass = isPaid => {
      return isPaid ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
    }

    const formatDate = dateString => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString()
    }

    const formatCurrency = amount => {
      return new Intl.NumberFormat('en-UG').format(amount)
    }

    const showPaymentModal = admission => {
      selectedAdmission.value = admission
      paymentForm.method = ''
      paymentForm.reference = ''
      paymentForm.date = new Date().toISOString().slice(0, 16)
      showPaymentModalFlag.value = true
    }

    const closePaymentModal = () => {
      showPaymentModalFlag.value = false
      selectedAdmission.value = null
      paymentForm.method = ''
      paymentForm.reference = ''
      paymentForm.date = ''
    }

    const processPayment = async () => {
      processingPayment.value = true

      try {
        const paymentData = {
          method: paymentForm.method,
          reference: paymentForm.reference,
          date: paymentForm.date,
          amount: selectedAdmission.value.confirmation_fee_amount
        }

        emit('process-payment', selectedAdmission.value, paymentData)
        closePaymentModal()
      } catch (error) {
        console.error('Error processing payment:', error)
      } finally {
        processingPayment.value = false
      }
    }

    return {
      showPaymentModalFlag,
      selectedAdmission,
      processingPayment,
      paymentForm,
      totalFees,
      paidFees,
      outstandingFees,
      getInitials,
      getPaymentStatusBadgeClass,
      formatDate,
      formatCurrency,
      showPaymentModal,
      closePaymentModal,
      processPayment
    }
  }
}
</script>
