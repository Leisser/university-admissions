<template>
    <div class="space-y-6">
      <!-- Header -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-gray-900">Payments</h1>
          <p class="text-gray-600">Manage your fee payments and invoices</p>
        </div>
        <Button @click="showPaymentModal = true" variant="primary">
          <CreditCardIcon class="h-5 w-5 mr-2" />
          Make Payment
        </Button>
      </div>

      <!-- Payment Summary -->
      <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-primary-100 rounded-lg">
                <CreditCardIcon class="h-6 w-6 text-primary-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Total Paid</p>
                <p class="text-2xl font-bold text-gray-900">UGX {{ formatCurrency(totalPaid) }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-warning-100 rounded-lg">
                <ExclamationTriangleIcon class="h-6 w-6 text-warning-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Pending</p>
                <p class="text-2xl font-bold text-gray-900">UGX {{ formatCurrency(pendingAmount) }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-error-100 rounded-lg">
                <ClockIcon class="h-6 w-6 text-error-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Overdue</p>
                <p class="text-2xl font-bold text-gray-900">UGX {{ formatCurrency(overdueAmount) }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-success-100 rounded-lg">
                <CheckCircleIcon class="h-6 w-6 text-success-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Completed</p>
                <p class="text-2xl font-bold text-gray-900">{{ completedPayments }}</p>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Recent Invoices -->
      <Card>
        <div class="card-header">
          <div class="flex items-center justify-between">
            <h3 class="text-lg font-semibold text-gray-900">Recent Invoices</h3>
            <router-link
              to="/invoices"
              class="text-sm text-primary-600 hover:text-primary-500 font-medium"
            >
              View all
            </router-link>
          </div>
        </div>
        <div class="card-body">
          <div v-if="loading" class="flex justify-center py-12">
            <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>

          <div v-else-if="invoices.length === 0" class="text-center py-12">
            <DocumentTextIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 class="text-lg font-medium text-gray-900 mb-2">No invoices found</h3>
            <p class="text-gray-500">Your invoices will appear here once they are generated.</p>
          </div>

          <div v-else class="space-y-4">
            <div
              v-for="invoice in invoices"
              :key="invoice.id"
              class="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200"
            >
              <div class="flex items-center">
                <div class="p-3 bg-primary-100 rounded-lg">
                  <DocumentTextIcon class="h-6 w-6 text-primary-600" />
                </div>
                <div class="ml-4">
                  <h4 class="text-sm font-medium text-gray-900">
                    Invoice #{{ invoice.invoice_number }}
                  </h4>
                  <p class="text-sm text-gray-500">{{ invoice.description }}</p>
                  <p class="text-xs text-gray-400">Due {{ formatDate(invoice.due_date) }}</p>
                </div>
              </div>
              
              <div class="flex items-center space-x-4">
                <div class="text-right">
                  <p class="text-sm font-medium text-gray-900">
                    UGX {{ formatCurrency(invoice.total_amount) }}
                  </p>
                  <Badge :variant="getInvoiceStatusVariant(invoice.status)">
                    {{ getInvoiceStatusText(invoice.status) }}
                  </Badge>
                </div>
                
                <div class="flex items-center space-x-2">
                  <Button
                    size="sm"
                    variant="outline"
                    @click="viewInvoice(invoice)"
                  >
                    <EyeIcon class="h-4 w-4" />
                  </Button>
                  <Button
                    v-if="invoice.status === 'sent'"
                    size="sm"
                    variant="primary"
                    @click="payInvoice(invoice)"
                  >
                    Pay Now
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </Card>

      <!-- Payment History -->
      <Card>
        <div class="card-header">
          <h3 class="text-lg font-semibold text-gray-900">Payment History</h3>
        </div>
        <div class="card-body">
          <div v-if="payments.length === 0" class="text-center py-12">
            <CreditCardIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 class="text-lg font-medium text-gray-900 mb-2">No payments found</h3>
            <p class="text-gray-500">Your payment history will appear here.</p>
          </div>

          <div v-else class="space-y-4">
            <div
              v-for="payment in payments"
              :key="payment.id"
              class="flex items-center justify-between p-4 border border-gray-200 rounded-lg"
            >
              <div class="flex items-center">
                <div class="p-3 bg-success-100 rounded-lg">
                  <CheckCircleIcon class="h-6 w-6 text-success-600" />
                </div>
                <div class="ml-4">
                  <h4 class="text-sm font-medium text-gray-900">
                    Payment #{{ payment.reference_number }}
                  </h4>
                  <p class="text-sm text-gray-500">{{ payment.description }}</p>
                  <p class="text-xs text-gray-400">{{ formatDate(payment.payment_date) }}</p>
                </div>
              </div>
              
              <div class="flex items-center space-x-4">
                <div class="text-right">
                  <p class="text-sm font-medium text-gray-900">
                    UGX {{ formatCurrency(payment.amount) }}
                  </p>
                  <Badge variant="success">Completed</Badge>
                </div>
                
                <Button
                  size="sm"
                  variant="outline"
                  @click="downloadReceipt(payment)"
                >
                  <ArrowDownTrayIcon class="h-4 w-4" />
                </Button>
              </div>
            </div>
          </div>
        </div>
      </Card>

      <!-- Make Payment Modal -->
      <Modal
        :is-open="showPaymentModal"
        title="Make Payment"
        @close="showPaymentModal = false"
      >
        <div class="space-y-4">
          <Select
            v-model="paymentForm.invoice_id"
            label="Select Invoice"
            :options="invoiceOptions"
            :error="paymentErrors.invoice_id"
            required
          />
          
          <Input
            v-model="paymentForm.amount"
            type="number"
            label="Amount (UGX)"
            placeholder="Enter amount"
            :error="paymentErrors.amount"
            required
          />
          
          <Select
            v-model="paymentForm.payment_method"
            label="Payment Method"
            :options="paymentMethodOptions"
            :error="paymentErrors.payment_method"
            required
          />
          
          <Input
            v-model="paymentForm.reference_number"
            label="Reference Number"
            placeholder="Enter reference number"
            :error="paymentErrors.reference_number"
            required
          />
          
          <div class="flex justify-end space-x-3">
            <Button
              variant="secondary"
              @click="showPaymentModal = false"
            >
              Cancel
            </Button>
            <Button
              variant="primary"
              :loading="processingPayment"
              @click="processPayment"
            >
              Process Payment
            </Button>
          </div>
        </div>
      </Modal>

      <!-- Invoice Details Modal -->
      <Modal
        :is-open="showInvoiceModal"
        title="Invoice Details"
        size="2xl"
        @close="showInvoiceModal = false"
      >
        <div v-if="selectedInvoice" class="space-y-6">
          <!-- Invoice Header -->
          <div class="flex items-center justify-between">
            <div>
              <h3 class="text-lg font-semibold text-gray-900">
                Invoice #{{ selectedInvoice.invoice_number }}
              </h3>
              <p class="text-sm text-gray-600">{{ selectedInvoice.description }}</p>
            </div>
            <Badge :variant="getInvoiceStatusVariant(selectedInvoice.status)">
              {{ getInvoiceStatusText(selectedInvoice.status) }}
            </Badge>
          </div>

          <!-- Invoice Details -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h4 class="font-medium text-gray-900 mb-3">Invoice Information</h4>
              <div class="space-y-2 text-sm">
                <div class="flex justify-between">
                  <span class="text-gray-600">Invoice Date:</span>
                  <span class="text-gray-900">{{ formatDate(selectedInvoice.invoice_date) }}</span>
                </div>
                <div class="flex justify-between">
                  <span class="text-gray-600">Due Date:</span>
                  <span class="text-gray-900">{{ formatDate(selectedInvoice.due_date) }}</span>
                </div>
                <div class="flex justify-between">
                  <span class="text-gray-600">Academic Year:</span>
                  <span class="text-gray-900">{{ selectedInvoice.academic_year }}</span>
                </div>
              </div>
            </div>

            <div>
              <h4 class="font-medium text-gray-900 mb-3">Payment Summary</h4>
              <div class="space-y-2 text-sm">
                <div class="flex justify-between">
                  <span class="text-gray-600">Subtotal:</span>
                  <span class="text-gray-900">UGX {{ formatCurrency(selectedInvoice.subtotal) }}</span>
                </div>
                <div class="flex justify-between">
                  <span class="text-gray-600">Tax:</span>
                  <span class="text-gray-900">UGX {{ formatCurrency(selectedInvoice.tax_amount) }}</span>
                </div>
                <div class="flex justify-between">
                  <span class="text-gray-600">Discount:</span>
                  <span class="text-gray-900">-UGX {{ formatCurrency(selectedInvoice.discount_amount) }}</span>
                </div>
                <div class="flex justify-between font-medium border-t pt-2">
                  <span class="text-gray-900">Total:</span>
                  <span class="text-gray-900">UGX {{ formatCurrency(selectedInvoice.total_amount) }}</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Invoice Items -->
          <div>
            <h4 class="font-medium text-gray-900 mb-3">Invoice Items</h4>
            <div class="overflow-x-auto">
              <table class="min-w-full divide-y divide-gray-200">
                <thead class="bg-gray-50">
                  <tr>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Description
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Amount
                    </th>
                  </tr>
                </thead>
                <tbody class="bg-white divide-y divide-gray-200">
                  <tr v-for="item in selectedInvoice.items" :key="item.id">
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {{ item.description }}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      UGX {{ formatCurrency(item.amount) }}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <div class="flex justify-end space-x-3">
            <Button
              variant="secondary"
              @click="showInvoiceModal = false"
            >
              Close
            </Button>
            <Button
              v-if="selectedInvoice.status === 'sent'"
              variant="primary"
              @click="payInvoice(selectedInvoice)"
            >
              Pay Now
            </Button>
          </div>
        </div>
      </Modal>
    </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useToast } from 'vue-toastification'
import {
  CreditCardIcon,
  ExclamationTriangleIcon,
  ClockIcon,
  CheckCircleIcon,
  DocumentTextIcon,
  EyeIcon,
  ArrowDownTrayIcon
} from '@heroicons/vue/24/outline'

import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Badge from '@/components/ui/Badge.vue'
import Modal from '@/components/ui/Modal.vue'
import { paymentsAPI } from '@/services/api'

export default {
  name: 'Payments',
  components: {
    CreditCardIcon,
    ExclamationTriangleIcon,
    ClockIcon,
    CheckCircleIcon,
    DocumentTextIcon,
    EyeIcon,
    ArrowDownTrayIcon,
    Card,
    Button,
    Input,
    Select,
    Badge,
    Modal
  },
  setup() {
    const toast = useToast()

    // State
    const invoices = ref([])
    const payments = ref([])
    const loading = ref(true)
    const processingPayment = ref(false)
    const showPaymentModal = ref(false)
    const showInvoiceModal = ref(false)
    const selectedInvoice = ref(null)

    // Payment form
    const paymentForm = reactive({
      invoice_id: '',
      amount: '',
      payment_method: '',
      reference_number: ''
    })

    const paymentErrors = reactive({})

    // Options
    const paymentMethodOptions = [
      { value: 'mobile_money', label: 'Mobile Money' },
      { value: 'bank_transfer', label: 'Bank Transfer' },
      { value: 'credit_card', label: 'Credit Card' },
      { value: 'cash', label: 'Cash' }
    ]

    // Computed
    const totalPaid = computed(() => {
      return payments.value.reduce((total, payment) => total + payment.amount, 0)
    })

    const pendingAmount = computed(() => {
      return invoices.value
        .filter(invoice => invoice.status === 'sent')
        .reduce((total, invoice) => total + invoice.total_amount, 0)
    })

    const overdueAmount = computed(() => {
      const today = new Date()
      return invoices.value
        .filter(invoice => invoice.status === 'overdue')
        .reduce((total, invoice) => total + invoice.total_amount, 0)
    })

    const completedPayments = computed(() => {
      return payments.value.length
    })

    const invoiceOptions = computed(() => {
      return invoices.value
        .filter(invoice => invoice.status === 'sent')
        .map(invoice => ({
          value: invoice.id,
          label: `Invoice #${invoice.invoice_number} - UGX ${formatCurrency(invoice.total_amount)}`
        }))
    })

    // Methods
    const fetchData = async () => {
      loading.value = true
      try {
        // Fetch invoices
        const invoicesResponse = await paymentsAPI.getInvoices()
        invoices.value = invoicesResponse.data.results || invoicesResponse.data || []

        // Fetch payments
        const paymentsResponse = await paymentsAPI.getAll()
        payments.value = paymentsResponse.data.results || paymentsResponse.data

      } catch (error) {
        console.error('Failed to fetch payment data:', error)
        toast.error('Failed to load payment data')
      } finally {
        loading.value = false
      }
    }

    const processPayment = async () => {
      // Validate form
      clearPaymentErrors()
      let isValid = true

      if (!paymentForm.invoice_id) {
        paymentErrors.invoice_id = 'Please select an invoice'
        isValid = false
      }

      if (!paymentForm.amount) {
        paymentErrors.amount = 'Amount is required'
        isValid = false
      }

      if (!paymentForm.payment_method) {
        paymentErrors.payment_method = 'Payment method is required'
        isValid = false
      }

      if (!paymentForm.reference_number) {
        paymentErrors.reference_number = 'Reference number is required'
        isValid = false
      }

      if (!isValid) return

      processingPayment.value = true

      try {
        await paymentsAPI.create(paymentForm)
        toast.success('Payment processed successfully!')
        showPaymentModal.value = false
        
        // Reset form
        paymentForm.invoice_id = ''
        paymentForm.amount = ''
        paymentForm.payment_method = ''
        paymentForm.reference_number = ''
        
        // Refresh data
        fetchData()
      } catch (error) {
        console.error('Failed to process payment:', error)
        toast.error('Failed to process payment')
      } finally {
        processingPayment.value = false
      }
    }

    const viewInvoice = (invoice) => {
      selectedInvoice.value = invoice
      showInvoiceModal.value = true
    }

    const payInvoice = (invoice) => {
      paymentForm.invoice_id = invoice.id
      paymentForm.amount = invoice.total_amount
      showInvoiceModal.value = false
      showPaymentModal.value = true
    }

    const downloadReceipt = async (payment) => {
      try {
        const response = await paymentsAPI.downloadReceipt(payment.id)
        // Handle file download
        const blob = new Blob([response.data])
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = `receipt-${payment.reference_number}.pdf`
        link.click()
        window.URL.revokeObjectURL(url)
        toast.success(`Receipt downloaded for payment #${payment.reference_number}`)
      } catch (error) {
        console.error('Failed to download receipt:', error)
        toast.error('Failed to download receipt')
      }
    }

    const getInvoiceStatusVariant = (status) => {
      const variants = {
        draft: 'default',
        sent: 'warning',
        paid: 'success',
        overdue: 'error',
        cancelled: 'default',
        refunded: 'info'
      }
      return variants[status] || 'default'
    }

    const getInvoiceStatusText = (status) => {
      const texts = {
        draft: 'Draft',
        sent: 'Pending',
        paid: 'Paid',
        overdue: 'Overdue',
        cancelled: 'Cancelled',
        refunded: 'Refunded'
      }
      return texts[status] || status
    }

    const formatCurrency = (amount) => {
      return new Intl.NumberFormat('en-UG', {
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
      }).format(amount)
    }

    const formatDate = (date) => {
      return new Date(date).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    const clearPaymentErrors = () => {
      Object.keys(paymentErrors).forEach(key => delete paymentErrors[key])
    }

    onMounted(() => {
      fetchData()
    })

    return {
      invoices,
      payments,
      loading,
      processingPayment,
      showPaymentModal,
      showInvoiceModal,
      selectedInvoice,
      paymentForm,
      paymentErrors,
      paymentMethodOptions,
      totalPaid,
      pendingAmount,
      overdueAmount,
      completedPayments,
      invoiceOptions,
      processPayment,
      viewInvoice,
      payInvoice,
      downloadReceipt,
      getInvoiceStatusVariant,
      getInvoiceStatusText,
      formatCurrency,
      formatDate
    }
  }
}
</script>
