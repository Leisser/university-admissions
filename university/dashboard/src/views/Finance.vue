<template>
  <div class="min-h-screen bg-gray-50/30 p-6 space-y-8">
    <!-- Enhanced Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-xl font-bold text-gray-900">Finance Management</h1>
        <p class="text-sm text-gray-600">Manage fees, payments, and financial operations</p>
      </div>
      <div class="flex items-center space-x-3">
        <Button @click="refreshAllData" variant="outline" size="sm">
          <ArrowPathIcon class="h-4 w-4 mr-2" />
          Refresh
        </Button>
      </div>
    </div>

    <!-- Enhanced Success Message -->
    <div v-if="successMessage" class="bg-gradient-to-r from-green-50 to-emerald-50 border border-green-200/50 rounded-2xl p-4 backdrop-blur-sm">
      <div class="flex">
        <div class="flex-shrink-0">
          <svg class="h-5 w-5 text-green-500" viewBox="0 0 20 20" fill="currentColor">
            <path
              fill-rule="evenodd"
              d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
              clip-rule="evenodd"
            />
          </svg>
        </div>
        <div class="ml-3">
          <p class="text-sm font-medium text-green-800">{{ successMessage }}</p>
        </div>
      </div>
    </div>

    <!-- Finance Stats -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
      <Card class="p-6">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-success-100 rounded-lg flex items-center justify-center">
              <span class="text-success-600 text-lg">💰</span>
            </div>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Total Revenue</p>
            <p class="text-2xl font-semibold text-gray-900">
              UGX {{ stats.total_revenue?.toLocaleString() || 0 }}
            </p>
          </div>
        </div>
      </Card>

      <Card class="p-6">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-primary-100 rounded-lg flex items-center justify-center">
              <span class="text-primary-600 text-lg">📊</span>
            </div>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Pending Payments</p>
            <p class="text-2xl font-semibold text-gray-900">
              UGX {{ stats.pending_payments?.toLocaleString() || 0 }}
            </p>
          </div>
        </div>
      </Card>

      <Card class="p-6">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-warning-100 rounded-lg flex items-center justify-center">
              <span class="text-warning-600 text-lg">📋</span>
            </div>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Total Invoices</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.total_invoices || 0 }}</p>
          </div>
        </div>
      </Card>

      <Card class="p-6">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-error-100 rounded-lg flex items-center justify-center">
              <span class="text-error-600 text-lg">💸</span>
            </div>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Overdue Payments</p>
            <p class="text-2xl font-semibold text-gray-900">
              UGX {{ stats.overdue_payments?.toLocaleString() || 0 }}
            </p>
          </div>
        </div>
      </Card>
    </div>

    <!-- Finance Tabs -->
    <div class="border-b border-gray-200">
      <nav class="-mb-px flex space-x-8">
        <button
          v-for="tab in tabs"
          :key="tab.id"
          :class="[
            'py-2 px-1 border-b-2 font-medium text-sm',
            activeTab === tab.id
              ? 'border-primary-500 text-primary-600'
              : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
          ]"
          @click="activeTab = tab.id"
        >
          {{ tab.name }}
        </button>
      </nav>
    </div>

    <!-- Fee Types Tab -->
    <div v-if="activeTab === 'fee-types'">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-lg font-medium text-gray-900">Fee Types</h2>
        <Button @click="showFeeTypeModal = true">
          <PlusIcon class="h-4 w-4 mr-2" />
          Create Fee Type
        </Button>
      </div>

      <!-- Filters -->
      <Card class="mb-6">
        <div class="p-6">
          <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Select
              v-model="feeTypeFilters.university_id"
              label="University"
              :options="universityOptions"
              placeholder="All Universities"
            />
            <Select
              v-model="feeTypeFilters.is_active"
              label="Status"
              :options="statusOptions"
              placeholder="All"
            />
            <div class="flex items-end gap-2">
              <Button @click="applyFeeTypeFilters" class="flex-1"> Apply Filters </Button>
              <Button @click="clearFeeTypeFilters" variant="outline" class="flex-1">
                Clear Filters
              </Button>
            </div>
          </div>
        </div>
      </Card>

      <Card>
        <DataTable
          :columns="feeTypeColumns"
          :data="feeTypes"
          :loading="loadingFeeTypes"
          :actions="feeTypeActions"
        />
      </Card>
    </div>

    <!-- Fee Structures Tab -->
    <div v-if="activeTab === 'fee-structures'">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-lg font-medium text-gray-900">Fee Structures</h2>
        <Button @click="showFeeStructureModal = true">
          <PlusIcon class="h-4 w-4 mr-2" />
          Create Fee Structure
        </Button>
      </div>

      <!-- Filters -->
      <Card class="mb-6">
        <div class="p-6">
          <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Select
              v-model="feeStructureFilters.university_id"
              label="University"
              :options="universityOptions"
              placeholder="All Universities"
            />
            <Select
              v-model="feeStructureFilters.program_id"
              label="Program"
              :options="programOptions"
              placeholder="All Programs"
            />
            <Select
              v-model="feeStructureFilters.fee_type_id"
              label="Fee Type"
              :options="feeTypeOptions"
              placeholder="All Fee Types"
            />
            <div class="flex items-end gap-2">
              <Button @click="applyFeeStructureFilters" class="flex-1"> Apply Filters </Button>
              <Button @click="clearFeeStructureFilters" variant="outline" class="flex-1">
                Clear Filters
              </Button>
            </div>
          </div>
        </div>
      </Card>

      <Card>
        <DataTable
          :columns="feeStructureColumns"
          :data="feeStructures"
          :loading="loadingFeeStructures"
          :actions="feeStructureActions"
        />
      </Card>
    </div>

    <!-- Program Intake Fee Structures Tab -->
    <div v-if="activeTab === 'program-intake-fee-structures'">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-lg font-medium text-gray-900">Program Intake Fee Structures</h2>
        <Button @click="showProgramIntakeFeeStructureModal = true">
          <PlusIcon class="h-4 w-4 mr-2" />
          Assign Fee Structure
        </Button>
      </div>

      <!-- Filters -->
      <Card class="mb-6">
        <div class="p-6">
          <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Select
              v-model="programIntakeFeeStructureFilters.program_intake_id"
              label="Program Intake"
              :options="programIntakeOptions"
              placeholder="All Program Intakes"
            />
            <Select
              v-model="programIntakeFeeStructureFilters.payment_timing"
              label="Payment Timing"
              :options="paymentTimingOptions"
              placeholder="All"
            />
            <Select
              v-model="programIntakeFeeStructureFilters.is_mandatory"
              label="Mandatory"
              :options="mandatoryOptions"
              placeholder="All"
            />
            <div class="flex items-end gap-2">
              <Button @click="applyProgramIntakeFeeStructureFilters" class="flex-1">
                Apply Filters
              </Button>
              <Button
                @click="clearProgramIntakeFeeStructureFilters"
                variant="outline"
                class="flex-1"
              >
                Clear Filters
              </Button>
            </div>
          </div>
        </div>
      </Card>

      <Card>
        <DataTable
          :columns="programIntakeFeeStructureColumns"
          :data="programIntakeFeeStructures"
          :loading="loadingProgramIntakeFeeStructures"
          :actions="programIntakeFeeStructureActions"
        />
      </Card>
    </div>

    <!-- Invoices Tab -->
    <div v-if="activeTab === 'invoices'">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-lg font-medium text-gray-900">Invoices</h2>
        <Button @click="showInvoiceModal = true">
          <PlusIcon class="h-4 w-4 mr-2" />
          Create Invoice
        </Button>
      </div>

      <Card>
        <DataTable
          :columns="invoiceColumns"
          :data="invoices"
          :loading="loadingInvoices"
          :actions="invoiceActions"
        />
      </Card>
    </div>

    <!-- Payments Tab -->
    <div v-if="activeTab === 'payments'">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-lg font-medium text-gray-900">Payments</h2>
        <Button @click="showPaymentModal = true">
          <PlusIcon class="h-4 w-4 mr-2" />
          Record Payment
        </Button>
      </div>

      <Card>
        <DataTable
          :columns="paymentColumns"
          :data="payments"
          :loading="loadingPayments"
          :actions="paymentActions"
        />
      </Card>
    </div>

    <!-- Financial Reports Tab -->
    <div v-if="activeTab === 'reports'">
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <div class="p-6">
            <h3 class="text-lg font-medium text-gray-900 mb-4">Generate Reports</h3>
            <div class="space-y-4">
              <Button @click="generateRevenueReport" :loading="generatingReport" class="w-full">
                Revenue Report
              </Button>
              <Button @click="generatePaymentReport" :loading="generatingReport" class="w-full">
                Payment Report
              </Button>
              <Button @click="generateOutstandingReport" :loading="generatingReport" class="w-full">
                Outstanding Payments Report
              </Button>
            </div>
          </div>
        </Card>

        <Card>
          <div class="p-6">
            <h3 class="text-lg font-medium text-gray-900 mb-4">Quick Actions</h3>
            <div class="space-y-4">
              <Button @click="sendPaymentReminders" :loading="sendingReminders" class="w-full">
                Send Payment Reminders
              </Button>
              <Button @click="processRefunds" :loading="processingRefunds" class="w-full">
                Process Refunds
              </Button>
              <Button @click="updateFeeStructures" :loading="updatingFees" class="w-full">
                Update Fee Structures
              </Button>
            </div>
          </div>
        </Card>
      </div>
    </div>

    <!-- Fee Type Modal -->
    <Modal
      :is-open="showFeeTypeModal || !!editingFeeType"
      :title="editingFeeType ? 'Edit Fee Type' : 'Create Fee Type'"
      size="lg"
      @close="closeFeeTypeModal"
    >
      <form @submit.prevent="handleFeeTypeSubmit" class="space-y-4">
        <Input
          v-model="feeTypeForm.code"
          label="Fee Type Code"
          placeholder="e.g., TUITION, REG, APP"
          :error="errors.code"
          required
        />

        <Input
          v-model="feeTypeForm.name"
          label="Fee Type Name"
          placeholder="e.g., Application Fee, Tuition Fee"
          :error="errors.name"
          required
        />

        <Textarea
          v-model="feeTypeForm.description"
          label="Description"
          placeholder="Enter fee type description"
          :error="errors.description"
        />

        <div class="flex items-center">
          <input
            v-model="feeTypeForm.is_mandatory"
            type="checkbox"
            id="is_mandatory"
            class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label for="is_mandatory" class="ml-2 block text-sm text-gray-900">
            Mandatory Fee Type
          </label>
        </div>

        <div class="flex items-center">
          <input
            v-model="feeTypeForm.is_active"
            type="checkbox"
            id="is_active"
            class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label for="is_active" class="ml-2 block text-sm text-gray-900"> Active Fee Type </label>
        </div>

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeFeeTypeModal"> Cancel </Button>
          <Button type="submit" :loading="submittingFeeType">
            {{ editingFeeType ? 'Update' : 'Create' }} Fee Type
          </Button>
        </div>
      </form>
    </Modal>

    <!-- Fee Structure Modal -->
    <Modal
      :is-open="showFeeStructureModal || !!editingFeeStructure"
      :title="editingFeeStructure ? 'Edit Fee Structure' : 'Create Fee Structure'"
      size="lg"
      @close="closeFeeStructureModal"
    >
      <form @submit.prevent="handleFeeStructureSubmit" class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Select
            v-model="feeStructureForm.university_id"
            label="University"
            :options="universityOptions"
            placeholder="Select University"
            :error="errors.university"
            required
          />

          <Select
            v-model="feeStructureForm.program_id"
            label="Program"
            :options="programOptions"
            placeholder="Select Program"
            :error="errors.program"
            required
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Select
            v-model="feeStructureForm.fee_type_id"
            label="Fee Type"
            :options="feeTypeOptions"
            placeholder="Select Fee Type"
            :error="errors.fee_type"
            required
          />

          <Input
            v-model="feeStructureForm.academic_year"
            label="Academic Year"
            placeholder="e.g., 2024/2025"
            :error="errors.academic_year"
            required
          />
        </div>

        <Input
          v-model="feeStructureForm.fee_name"
          label="Fee Name"
          placeholder="e.g., Semester 1 Tuition Fee"
          :error="errors.fee_name"
          required
        />

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="feeStructureForm.amount"
            type="number"
            step="0.01"
            min="0"
            label="Amount (UGX)"
            placeholder="2500000.00"
            :error="errors.amount"
            required
          />

          <Select
            v-model="feeStructureForm.payment_frequency"
            label="Payment Frequency"
            :options="paymentFrequencyOptions"
            placeholder="Select Frequency"
            :error="errors.payment_frequency"
            required
          />
        </div>

        <Input
          v-model="feeStructureForm.due_date"
          type="date"
          label="Due Date"
          :error="errors.due_date"
        />

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="feeStructureForm.late_fee_amount"
            type="number"
            step="0.01"
            min="0"
            label="Late Fee Amount (UGX)"
            placeholder="50000.00"
            :error="errors.late_fee_amount"
          />

          <Input
            v-model="feeStructureForm.late_fee_percentage"
            type="number"
            step="0.01"
            min="0"
            max="100"
            label="Late Fee Percentage (%)"
            placeholder="5.00"
            :error="errors.late_fee_percentage"
          />
        </div>

        <Textarea
          v-model="feeStructureForm.description"
          label="Description"
          placeholder="Enter fee structure description"
          :error="errors.description"
        />

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div class="flex items-center">
            <input
              v-model="feeStructureForm.is_mandatory"
              type="checkbox"
              id="is_mandatory_fs"
              class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
            />
            <label for="is_mandatory_fs" class="ml-2 block text-sm text-gray-900">
              Mandatory Fee
            </label>
          </div>

          <div class="flex items-center">
            <input
              v-model="feeStructureForm.is_active"
              type="checkbox"
              id="is_active_fs"
              class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
            />
            <label for="is_active_fs" class="ml-2 block text-sm text-gray-900">
              Active Fee Structure
            </label>
          </div>
        </div>

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeFeeStructureModal"> Cancel </Button>
          <Button type="submit" :loading="submittingFeeStructure">
            {{ editingFeeStructure ? 'Update' : 'Create' }} Fee Structure
          </Button>
        </div>
      </form>
    </Modal>

    <!-- Program Intake Fee Structure Modal -->
    <Modal
      :is-open="showProgramIntakeFeeStructureModal || !!editingProgramIntakeFeeStructure"
      :title="
        editingProgramIntakeFeeStructure
          ? 'Edit Program Intake Fee Structure'
          : 'Assign Fee Structure to Program Intake'
      "
      size="lg"
      @close="closeProgramIntakeFeeStructureModal"
    >
      <form @submit.prevent="handleProgramIntakeFeeStructureSubmit" class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Select
            v-model="programIntakeFeeStructureForm.program_intake_id"
            label="Program Intake"
            :options="programIntakeOptions"
            placeholder="Select Program Intake"
            :error="errors.program_intake"
            required
          />

          <Select
            v-model="programIntakeFeeStructureForm.fee_structure_id"
            label="Fee Structure"
            :options="feeStructureOptions"
            placeholder="Select Fee Structure"
            :error="errors.fee_structure"
            required
          />
        </div>

        <Select
          v-model="programIntakeFeeStructureForm.payment_timing"
          label="Payment Timing"
          :options="paymentTimingOptions"
          placeholder="Select Payment Timing"
          :error="errors.payment_timing"
          required
        />

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="programIntakeFeeStructureForm.amount_override"
            type="number"
            step="0.01"
            min="0"
            label="Amount Override (UGX)"
            placeholder="Override default amount"
            :error="errors.amount_override"
          />

          <Input
            v-model="programIntakeFeeStructureForm.discount_percentage"
            type="number"
            step="0.01"
            min="0"
            max="100"
            label="Discount Percentage (%)"
            placeholder="0.00"
            :error="errors.discount_percentage"
          />
        </div>

        <Input
          v-model="programIntakeFeeStructureForm.due_date_override"
          type="date"
          label="Due Date Override"
          :error="errors.due_date_override"
        />

        <Input
          v-model="programIntakeFeeStructureForm.grace_period_days"
          type="number"
          min="0"
          label="Grace Period (Days)"
          placeholder="0"
          :error="errors.grace_period_days"
        />

        <Textarea
          v-model="programIntakeFeeStructureForm.notes"
          label="Notes"
          placeholder="Additional notes for this fee assignment"
          :error="errors.notes"
        />

        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div class="flex items-center">
            <input
              v-model="programIntakeFeeStructureForm.is_mandatory"
              type="checkbox"
              id="is_mandatory_pifs"
              class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
            />
            <label for="is_mandatory_pifs" class="ml-2 block text-sm text-gray-900">
              Mandatory
            </label>
          </div>

          <div class="flex items-center">
            <input
              v-model="programIntakeFeeStructureForm.is_waivable"
              type="checkbox"
              id="is_waivable_pifs"
              class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
            />
            <label for="is_waivable_pifs" class="ml-2 block text-sm text-gray-900">
              Waivable
            </label>
          </div>

          <div class="flex items-center">
            <input
              v-model="programIntakeFeeStructureForm.is_active"
              type="checkbox"
              id="is_active_pifs"
              class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
            />
            <label for="is_active_pifs" class="ml-2 block text-sm text-gray-900"> Active </label>
          </div>
        </div>

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeProgramIntakeFeeStructureModal"> Cancel </Button>
          <Button type="submit" :loading="submittingProgramIntakeFeeStructure">
            {{ editingProgramIntakeFeeStructure ? 'Update' : 'Assign' }} Fee Structure
          </Button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, onMounted, watch, computed } from 'vue'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Textarea from '@/components/ui/Textarea.vue'
import Select from '@/components/ui/Select.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import api from '@/services/api'
import { ArrowPathIcon, PlusIcon } from '@heroicons/vue/24/outline'

export default {
  name: 'Finance',
  components: {
    Card,
    Button,
    Input,
    Textarea,
    Select,
    Modal,
    DataTable,
    ArrowPathIcon,
    PlusIcon
  },
  setup() {
    const activeTab = ref('fee-types')
    const successMessage = ref('')
    const stats = ref({
      total_revenue: 0,
      pending_payments: 0,
      total_invoices: 0,
      overdue_payments: 0
    })

    // Fee Types
    const feeTypes = ref([])
    const loadingFeeTypes = ref(false)
    const showFeeTypeModal = ref(false)
    const editingFeeType = ref(null)
    const submittingFeeType = ref(false)
    const feeTypeForm = reactive({
      code: '',
      name: '',
      description: '',
      is_mandatory: true,
      is_active: true
    })

    // Fee Structures
    const feeStructures = ref([])
    const loadingFeeStructures = ref(false)
    const showFeeStructureModal = ref(false)
    const editingFeeStructure = ref(null)
    const submittingFeeStructure = ref(false)
    const feeStructureForm = reactive({
      university_id: '',
      program_id: '',
      fee_type_id: '',
      academic_year: '',
      fee_name: '',
      amount: '',
      payment_frequency: 'per_semester',
      due_date: '',
      late_fee_amount: '',
      late_fee_percentage: '',
      description: '',
      is_mandatory: true,
      is_active: true
    })

    // Program Intake Fee Structures
    const programIntakeFeeStructures = ref([])
    const loadingProgramIntakeFeeStructures = ref(false)
    const showProgramIntakeFeeStructureModal = ref(false)
    const editingProgramIntakeFeeStructure = ref(null)
    const submittingProgramIntakeFeeStructure = ref(false)
    const programIntakeFeeStructureForm = reactive({
      program_intake_id: '',
      fee_structure_id: '',
      payment_timing: 'after_acceptance',
      amount_override: '',
      discount_percentage: '',
      due_date_override: '',
      grace_period_days: '',
      notes: '',
      is_mandatory: true,
      is_waivable: false,
      is_active: true
    })

    // Invoices
    const invoices = ref([])
    const loadingInvoices = ref(false)
    const showInvoiceModal = ref(false)

    // Payments
    const payments = ref([])
    const loadingPayments = ref(false)
    const showPaymentModal = ref(false)

    // Reports
    const generatingReport = ref(false)
    const sendingReminders = ref(false)
    const processingRefunds = ref(false)
    const updatingFees = ref(false)

    // Options
    const universityOptions = ref([])
    const programOptions = ref([])
    const feeTypeOptions = ref([])
    const programIntakeOptions = ref([])
    const feeStructureOptions = ref([])

    // Filters
    const feeTypeFilters = reactive({
      university_id: '',
      is_active: ''
    })

    const feeStructureFilters = reactive({
      university_id: '',
      program_id: '',
      fee_type_id: ''
    })

    const programIntakeFeeStructureFilters = reactive({
      program_intake_id: '',
      payment_timing: '',
      is_mandatory: ''
    })

    // Errors
    const errors = reactive({})

    const tabs = [
      { id: 'fee-types', name: 'Fee Types' },
      { id: 'fee-structures', name: 'Fee Structures' },
      { id: 'program-intake-fee-structures', name: 'Program Intake Fee Structures' },
      { id: 'invoices', name: 'Invoices' },
      { id: 'payments', name: 'Payments' },
      { id: 'reports', name: 'Reports' }
    ]

    const statusOptions = [
      { value: '', label: 'All' },
      { value: 'true', label: 'Active' },
      { value: 'false', label: 'Inactive' }
    ]

    const mandatoryOptions = [
      { value: '', label: 'All' },
      { value: 'true', label: 'Mandatory' },
      { value: 'false', label: 'Optional' }
    ]

    const paymentFrequencyOptions = [
      { value: 'one_time', label: 'One Time' },
      { value: 'per_semester', label: 'Per Semester' },
      { value: 'per_year', label: 'Per Year' },
      { value: 'per_month', label: 'Per Month' },
      { value: 'per_course', label: 'Per Course' }
    ]

    const paymentTimingOptions = [
      { value: '', label: 'All' },
      { value: 'before_application', label: 'Before Application' },
      { value: 'after_acceptance', label: 'After Acceptance' },
      { value: 'before_enrollment', label: 'Before Enrollment' },
      { value: 'after_enrollment', label: 'After Enrollment' },
      { value: 'per_semester', label: 'Per Semester' },
      { value: 'per_year', label: 'Per Year' },
      { value: 'on_demand', label: 'On Demand' }
    ]

    const feeTypeColumns = [
      {
        key: 'code',
        header: 'Code'
      },
      {
        key: 'name',
        header: 'Fee Type Name'
      },
      {
        key: 'university',
        header: 'University',
        render: value => {
          if (!value) return ''
          return value.replace(/\s*\([^)]*\)$/, '').trim()
        }
      },
      {
        key: 'is_mandatory',
        header: 'Mandatory',
        render: value => (value ? 'Yes' : 'No')
      },
      {
        key: 'is_active',
        header: 'Status',
        render: value => `
          <span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
            value ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
          }">
            ${value ? 'Active' : 'Inactive'}
          </span>
        `
      },
      {
        key: 'created_at',
        header: 'Created',
        render: value => new Date(value).toLocaleDateString()
      }
    ]

    const feeTypeActions = feeType => `
      <div class="flex items-center space-x-2">
        <button
          onclick="window.editFeeType('${feeType.id}')"
          class="text-primary-600 hover:text-primary-900 text-sm font-medium"
        >
          Edit
        </button>
        <button
          onclick="window.deleteFeeType('${feeType.id}')"
          class="text-red-600 hover:text-red-900 text-sm font-medium"
        >
          Delete
        </button>
      </div>
    `

    const feeStructureColumns = [
      {
        key: 'fee_name',
        header: 'Fee Name'
      },
      {
        key: 'university',
        header: 'University',
        render: value => {
          if (!value) return ''
          return value.replace(/\s*\([^)]*\)$/, '').trim()
        }
      },
      {
        key: 'program',
        header: 'Program',
        render: value => {
          if (!value) return ''
          return value.replace(/\s*\([^)]*\)$/, '').trim()
        }
      },
      {
        key: 'fee_type',
        header: 'Fee Type'
      },
      {
        key: 'amount',
        header: 'Amount',
        render: value => `UGX ${value?.toLocaleString() || 0}`
      },
      {
        key: 'payment_frequency',
        header: 'Frequency',
        render: value => value.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())
      },
      {
        key: 'academic_year',
        header: 'Academic Year'
      },
      {
        key: 'is_active',
        header: 'Status',
        render: value => `
          <span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
            value ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
          }">
            ${value ? 'Active' : 'Inactive'}
          </span>
        `
      }
    ]

    const feeStructureActions = structure => `
      <div class="flex items-center space-x-2">
        <button
          onclick="window.editFeeStructure('${structure.id}')"
          class="text-primary-600 hover:text-primary-900 text-sm font-medium"
        >
          Edit
        </button>
        <button
          onclick="window.deleteFeeStructure('${structure.id}')"
          class="text-red-600 hover:text-red-900 text-sm font-medium"
        >
          Delete
        </button>
      </div>
    `

    const programIntakeFeeStructureColumns = [
      {
        key: 'program_intake',
        header: 'Program Intake',
        render: value => {
          if (!value) return ''
          return value.replace(/\s*\([^)]*\)$/, '').trim()
        }
      },
      {
        key: 'fee_structure',
        header: 'Fee Structure'
      },
      {
        key: 'payment_timing',
        header: 'Payment Timing',
        render: value => value.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())
      },
      {
        key: 'effective_amount',
        header: 'Effective Amount',
        render: value => `UGX ${value?.toLocaleString() || 0}`
      },
      {
        key: 'is_mandatory',
        header: 'Mandatory',
        render: value => (value ? 'Yes' : 'No')
      },
      {
        key: 'is_waivable',
        header: 'Waivable',
        render: value => (value ? 'Yes' : 'No')
      },
      {
        key: 'is_active',
        header: 'Status',
        render: value => `
          <span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
            value ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
          }">
            ${value ? 'Active' : 'Inactive'}
          </span>
        `
      }
    ]

    const programIntakeFeeStructureActions = assignment => `
      <div class="flex items-center space-x-2">
        <button
          onclick="window.editProgramIntakeFeeStructure('${assignment.id}')"
          class="text-primary-600 hover:text-primary-900 text-sm font-medium"
        >
          Edit
        </button>
        <button
          onclick="window.deleteProgramIntakeFeeStructure('${assignment.id}')"
          class="text-red-600 hover:text-red-900 text-sm font-medium"
        >
          Delete
        </button>
      </div>
    `

    const invoiceColumns = [
      {
        key: 'invoice_number',
        header: 'Invoice #'
      },
      {
        key: 'student',
        header: 'Student'
      },
      {
        key: 'total_amount',
        header: 'Amount',
        render: value => `UGX ${value?.toLocaleString() || 0}`
      },
      {
        key: 'status',
        header: 'Status',
        render: value => {
          const statusColors = {
            paid: 'bg-green-100 text-green-800',
            pending: 'bg-yellow-100 text-yellow-800',
            overdue: 'bg-red-100 text-red-800'
          }
          return `<span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${statusColors[value] || 'bg-gray-100 text-gray-800'}">${value}</span>`
        }
      },
      {
        key: 'due_date',
        header: 'Due Date',
        render: value => new Date(value).toLocaleDateString()
      }
    ]

    const invoiceActions = invoice => `
      <div class="flex items-center space-x-2">
        <button
          onclick="window.viewInvoice('${invoice.id}')"
          class="text-primary-600 hover:text-primary-900 text-sm font-medium"
        >
          View
        </button>
        <button
          onclick="window.sendInvoice('${invoice.id}')"
          class="text-warning-600 hover:text-warning-900 text-sm font-medium"
        >
          Send
        </button>
      </div>
    `

    const paymentColumns = [
      {
        key: 'payment_reference',
        header: 'Reference'
      },
      {
        key: 'student',
        header: 'Student'
      },
      {
        key: 'amount',
        header: 'Amount',
        render: value => `UGX ${value?.toLocaleString() || 0}`
      },
      {
        key: 'payment_method',
        header: 'Method'
      },
      {
        key: 'status',
        header: 'Status',
        render: value => {
          const statusColors = {
            completed: 'bg-green-100 text-green-800',
            pending: 'bg-yellow-100 text-yellow-800',
            failed: 'bg-red-100 text-red-800'
          }
          return `<span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${statusColors[value] || 'bg-gray-100 text-gray-800'}">${value}</span>`
        }
      },
      {
        key: 'created_at',
        header: 'Date',
        render: value => new Date(value).toLocaleDateString()
      }
    ]

    const paymentActions = payment => `
      <div class="flex items-center space-x-2">
        <button
          onclick="window.viewPayment('${payment.id}')"
          class="text-primary-600 hover:text-primary-900 text-sm font-medium"
        >
          View
        </button>
        <button
          onclick="window.refundPayment('${payment.id}')"
          class="text-warning-600 hover:text-warning-900 text-sm font-medium"
        >
          Refund
        </button>
      </div>
    `

    // Fetch Functions
    const fetchStats = async () => {
      try {
        const response = await api.get('/finance/stats/')
        stats.value = response.data
      } catch (error) {
        console.error('Error fetching finance stats:', error)
      }
    }

    const fetchFeeTypes = async () => {
      loadingFeeTypes.value = true
      try {
        const params = new URLSearchParams()
        if (feeTypeFilters.university_id) params.append('university', feeTypeFilters.university_id)
        if (feeTypeFilters.is_active) params.append('is_active', feeTypeFilters.is_active)

        const response = await api.get(`/finance/fee-types/?${params}`)
        feeTypes.value = response.data.results || response.data
        console.log('Fetched fee types:', feeTypes.value)
      } catch (error) {
        console.error('Error fetching fee types:', error)
      } finally {
        loadingFeeTypes.value = false
      }
    }

    const fetchFeeStructures = async () => {
      loadingFeeStructures.value = true
      try {
        const params = new URLSearchParams()
        if (feeStructureFilters.university_id)
          params.append('university', feeStructureFilters.university_id)
        if (feeStructureFilters.program_id) params.append('program', feeStructureFilters.program_id)
        if (feeStructureFilters.fee_type_id)
          params.append('fee_type', feeStructureFilters.fee_type_id)

        const response = await api.get(`/finance/fee-structures/?${params}`)
        feeStructures.value = response.data.results || response.data
        console.log('Fetched fee structures:', feeStructures.value)
      } catch (error) {
        console.error('Error fetching fee structures:', error)
      } finally {
        loadingFeeStructures.value = false
      }
    }

    const fetchProgramIntakeFeeStructures = async () => {
      loadingProgramIntakeFeeStructures.value = true
      try {
        const params = new URLSearchParams()
        if (programIntakeFeeStructureFilters.program_intake_id)
          params.append('program_intake', programIntakeFeeStructureFilters.program_intake_id)
        if (programIntakeFeeStructureFilters.payment_timing)
          params.append('payment_timing', programIntakeFeeStructureFilters.payment_timing)
        if (programIntakeFeeStructureFilters.is_mandatory)
          params.append('is_mandatory', programIntakeFeeStructureFilters.is_mandatory)

        const response = await api.get(`/admissions/program-intake-fee-structures/?${params}`)
        programIntakeFeeStructures.value = response.data.results || response.data
        console.log('Fetched program intake fee structures:', programIntakeFeeStructures.value)
      } catch (error) {
        console.error('Error fetching program intake fee structures:', error)
      } finally {
        loadingProgramIntakeFeeStructures.value = false
      }
    }

    const fetchInvoices = async () => {
      loadingInvoices.value = true
      try {
        const response = await api.get('/finance/invoices/')
        invoices.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching invoices:', error)
      } finally {
        loadingInvoices.value = false
      }
    }

    const fetchPayments = async () => {
      loadingPayments.value = true
      try {
        const response = await api.get('/finance/payments/')
        payments.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching payments:', error)
      } finally {
        loadingPayments.value = false
      }
    }

    // Options Fetch Functions
    const fetchUniversities = async () => {
      try {
        const response = await api.get('/universities/')
        const universities = response.data.results || response.data
        universityOptions.value = [
          { value: '', label: 'All Universities' },
          ...universities.map(uni => ({
            value: uni.id,
            label: uni.name.replace(/\s*\([^)]*\)$/, '').trim()
          }))
        ]
      } catch (error) {
        console.error('Error fetching universities:', error)
      }
    }

    const fetchPrograms = async () => {
      try {
        const response = await api.get('/admissions/programs/')
        const programs = response.data.results || response.data
        programOptions.value = [
          { value: '', label: 'All Programs' },
          ...programs.map(prog => ({
            value: prog.id,
            label: prog.name.replace(/\s*\([^)]*\)$/, '').trim()
          }))
        ]
      } catch (error) {
        console.error('Error fetching programs:', error)
      }
    }

    const fetchFeeTypesForOptions = async () => {
      try {
        const response = await api.get('/finance/fee-types/')
        const feeTypes = response.data.results || response.data
        feeTypeOptions.value = [
          { value: '', label: 'All Fee Types' },
          ...feeTypes.map(ft => ({
            value: ft.id,
            label: ft.name
          }))
        ]
      } catch (error) {
        console.error('Error fetching fee types for options:', error)
      }
    }

    const fetchProgramIntakes = async () => {
      try {
        const response = await api.get('/admissions/program-intakes/')
        const programIntakes = response.data.results || response.data
        programIntakeOptions.value = [
          { value: '', label: 'All Program Intakes' },
          ...programIntakes.map(pi => ({
            value: pi.id,
            label: `${pi.program.replace(/\s*\([^)]*\)$/, '').trim()} - ${pi.intake.replace(/\s*\([^)]*\)$/, '').trim()}`
          }))
        ]
      } catch (error) {
        console.error('Error fetching program intakes:', error)
      }
    }

    const fetchFeeStructuresForOptions = async () => {
      try {
        const response = await api.get('/finance/fee-structures/')
        const feeStructures = response.data.results || response.data
        feeStructureOptions.value = [
          { value: '', label: 'All Fee Structures' },
          ...feeStructures.map(fs => ({
            value: fs.id,
            label: fs.fee_name
          }))
        ]
      } catch (error) {
        console.error('Error fetching fee structures for options:', error)
      }
    }

    // Filter Functions
    const applyFeeTypeFilters = () => {
      fetchFeeTypes()
    }

    const clearFeeTypeFilters = () => {
      feeTypeFilters.university_id = ''
      feeTypeFilters.is_active = ''
      fetchFeeTypes()
    }

    const applyFeeStructureFilters = () => {
      fetchFeeStructures()
    }

    const clearFeeStructureFilters = () => {
      feeStructureFilters.university_id = ''
      feeStructureFilters.program_id = ''
      feeStructureFilters.fee_type_id = ''
      fetchFeeStructures()
    }

    const applyProgramIntakeFeeStructureFilters = () => {
      fetchProgramIntakeFeeStructures()
    }

    const clearProgramIntakeFeeStructureFilters = () => {
      programIntakeFeeStructureFilters.program_intake_id = ''
      programIntakeFeeStructureFilters.payment_timing = ''
      programIntakeFeeStructureFilters.is_mandatory = ''
      fetchProgramIntakeFeeStructures()
    }

    // Form Submit Functions
    const handleFeeTypeSubmit = async () => {
      submittingFeeType.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        const submitData = { ...feeTypeForm }

        // Get current user's university from active account
        const currentUserResponse = await api.get('/auth/current-user/')
        const currentUser = currentUserResponse.data
        if (currentUser.active_account && currentUser.active_account.university) {
          submitData.university_id = currentUser.active_account.university.id
        } else {
          throw new Error('No active university account found')
        }

        const url = editingFeeType.value
          ? `/finance/fee-types/${editingFeeType.value.id}/`
          : '/finance/fee-types/'
        const method = editingFeeType.value ? 'PUT' : 'POST'

        console.log('Submitting fee type data:', submitData)

        const response = await api({
          method,
          url,
          data: submitData
        })

        if (response.status === 200 || response.status === 201) {
          closeFeeTypeModal()
          fetchFeeTypes()
          successMessage.value = `Fee type ${editingFeeType.value ? 'updated' : 'created'} successfully!`
          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
        }
      } catch (error) {
        console.error('Error submitting fee type:', error)
        if (error.response?.data) {
          console.error('Error response data:', error.response.data)
          Object.assign(errors, error.response.data)
        }
      } finally {
        submittingFeeType.value = false
      }
    }

    const handleFeeStructureSubmit = async () => {
      submittingFeeStructure.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        const submitData = { ...feeStructureForm }

        // Get current user's university from active account if not already set
        if (!submitData.university_id) {
          const currentUserResponse = await api.get('/auth/current-user/')
          const currentUser = currentUserResponse.data
          if (currentUser.active_account && currentUser.active_account.university) {
            submitData.university_id = currentUser.active_account.university.id
          } else {
            throw new Error('No active university account found')
          }
        }

        // Clean up empty values
        if (!submitData.late_fee_amount) delete submitData.late_fee_amount
        if (!submitData.late_fee_percentage) delete submitData.late_fee_percentage
        if (!submitData.due_date) delete submitData.due_date
        if (!submitData.description) delete submitData.description

        const url = editingFeeStructure.value
          ? `/finance/fee-structures/${editingFeeStructure.value.id}/`
          : '/finance/fee-structures/'
        const method = editingFeeStructure.value ? 'PUT' : 'POST'

        console.log('Submitting fee structure data:', submitData)

        const response = await api({
          method,
          url,
          data: submitData
        })

        if (response.status === 200 || response.status === 201) {
          closeFeeStructureModal()
          fetchFeeStructures()
          successMessage.value = `Fee structure ${editingFeeStructure.value ? 'updated' : 'created'} successfully!`
          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
        }
      } catch (error) {
        console.error('Error submitting fee structure:', error)
        if (error.response?.data) {
          console.error('Error response data:', error.response.data)
          Object.assign(errors, error.response.data)
        }
      } finally {
        submittingFeeStructure.value = false
      }
    }

    const handleProgramIntakeFeeStructureSubmit = async () => {
      submittingProgramIntakeFeeStructure.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        const submitData = { ...programIntakeFeeStructureForm }

        // Clean up empty values
        if (!submitData.amount_override) delete submitData.amount_override
        if (!submitData.discount_percentage) delete submitData.discount_percentage
        if (!submitData.due_date_override) delete submitData.due_date_override
        if (!submitData.grace_period_days) delete submitData.grace_period_days
        if (!submitData.notes) delete submitData.notes

        const url = editingProgramIntakeFeeStructure.value
          ? `/admissions/program-intake-fee-structures/${editingProgramIntakeFeeStructure.value.id}/`
          : '/admissions/program-intake-fee-structures/'
        const method = editingProgramIntakeFeeStructure.value ? 'PUT' : 'POST'

        const response = await api({
          method,
          url,
          data: submitData
        })

        if (response.status === 200 || response.status === 201) {
          closeProgramIntakeFeeStructureModal()
          fetchProgramIntakeFeeStructures()
          successMessage.value = `Program intake fee structure ${editingProgramIntakeFeeStructure.value ? 'updated' : 'assigned'} successfully!`
          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
        }
      } catch (error) {
        if (error.response?.data) {
          Object.assign(errors, error.response.data)
        }
        console.error('Error submitting program intake fee structure:', error)
      } finally {
        submittingProgramIntakeFeeStructure.value = false
      }
    }

    // Modal Functions
    const closeFeeTypeModal = () => {
      showFeeTypeModal.value = false
      editingFeeType.value = null
      Object.keys(feeTypeForm).forEach(key => {
        if (key === 'is_mandatory' || key === 'is_active') {
          feeTypeForm[key] = true
        } else {
          feeTypeForm[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const closeFeeStructureModal = () => {
      showFeeStructureModal.value = false
      editingFeeStructure.value = null
      Object.keys(feeStructureForm).forEach(key => {
        if (key === 'is_mandatory' || key === 'is_active') {
          feeStructureForm[key] = true
        } else if (key === 'payment_frequency') {
          feeStructureForm[key] = 'per_semester'
        } else {
          feeStructureForm[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const closeProgramIntakeFeeStructureModal = () => {
      showProgramIntakeFeeStructureModal.value = false
      editingProgramIntakeFeeStructure.value = null
      Object.keys(programIntakeFeeStructureForm).forEach(key => {
        if (key === 'is_mandatory' || key === 'is_active') {
          programIntakeFeeStructureForm[key] = true
        } else if (key === 'is_waivable') {
          programIntakeFeeStructureForm[key] = false
        } else if (key === 'payment_timing') {
          programIntakeFeeStructureForm[key] = 'after_acceptance'
        } else {
          programIntakeFeeStructureForm[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    // Edit Functions
    const editFeeType = id => {
      const feeType = feeTypes.value.find(ft => ft.id === id)
      if (feeType) {
        Object.assign(feeTypeForm, {
          code: feeType.code,
          name: feeType.name,
          description: feeType.description,
          is_mandatory: feeType.is_mandatory,
          is_active: feeType.is_active
        })
        editingFeeType.value = feeType
        showFeeTypeModal.value = true
      }
    }

    const editFeeStructure = id => {
      const feeStructure = feeStructures.value.find(fs => fs.id === id)
      if (feeStructure) {
        Object.assign(feeStructureForm, {
          university_id: feeStructure.university?.id || '',
          program_id: feeStructure.program?.id || '',
          fee_type_id: feeStructure.fee_type?.id || '',
          academic_year: feeStructure.academic_year,
          fee_name: feeStructure.fee_name,
          amount: feeStructure.amount,
          payment_frequency: feeStructure.payment_frequency,
          due_date: feeStructure.due_date,
          late_fee_amount: feeStructure.late_fee_amount,
          late_fee_percentage: feeStructure.late_fee_percentage,
          description: feeStructure.description,
          is_mandatory: feeStructure.is_mandatory,
          is_active: feeStructure.is_active
        })
        editingFeeStructure.value = feeStructure
        showFeeStructureModal.value = true
      }
    }

    const editProgramIntakeFeeStructure = id => {
      const assignment = programIntakeFeeStructures.value.find(pifs => pifs.id === id)
      if (assignment) {
        Object.assign(programIntakeFeeStructureForm, {
          program_intake_id: assignment.program_intake?.id || '',
          fee_structure_id: assignment.fee_structure?.id || '',
          payment_timing: assignment.payment_timing,
          amount_override: assignment.amount_override,
          discount_percentage: assignment.discount_percentage,
          due_date_override: assignment.due_date_override,
          grace_period_days: assignment.grace_period_days,
          notes: assignment.notes,
          is_mandatory: assignment.is_mandatory,
          is_waivable: assignment.is_waivable,
          is_active: assignment.is_active
        })
        editingProgramIntakeFeeStructure.value = assignment
        showProgramIntakeFeeStructureModal.value = true
      }
    }

    // Delete Functions
    const deleteFeeType = async id => {
      if (confirm('Are you sure you want to delete this fee type?')) {
        try {
          await api.delete(`/finance/fee-types/${id}/`)
          fetchFeeTypes()
          successMessage.value = 'Fee type deleted successfully!'
          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
        } catch (error) {
          console.error('Error deleting fee type:', error)
        }
      }
    }

    const deleteFeeStructure = async id => {
      if (confirm('Are you sure you want to delete this fee structure?')) {
        try {
          await api.delete(`/finance/fee-structures/${id}/`)
          fetchFeeStructures()
          successMessage.value = 'Fee structure deleted successfully!'
          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
        } catch (error) {
          console.error('Error deleting fee structure:', error)
        }
      }
    }

    const deleteProgramIntakeFeeStructure = async id => {
      if (
        confirm('Are you sure you want to delete this program intake fee structure assignment?')
      ) {
        try {
          await api.delete(`/admissions/program-intake-fee-structures/${id}/`)
          fetchProgramIntakeFeeStructures()
          successMessage.value = 'Program intake fee structure assignment deleted successfully!'
          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
        } catch (error) {
          console.error('Error deleting program intake fee structure:', error)
        }
      }
    }

    // Refresh Function
    const refreshAllData = () => {
      fetchStats()
      fetchFeeTypes()
      fetchFeeStructures()
      fetchProgramIntakeFeeStructures()
      fetchInvoices()
      fetchPayments()
    }

    // Report Functions
    const generateRevenueReport = async () => {
      generatingReport.value = true
      try {
        const response = await api.get('/finance/reports/revenue/')
        // Download report
        const blob = new Blob([response.data], { type: 'application/pdf' })
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = 'revenue-report.pdf'
        a.click()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('Error generating revenue report:', error)
      } finally {
        generatingReport.value = false
      }
    }

    const generatePaymentReport = async () => {
      generatingReport.value = true
      try {
        const response = await api.get('/finance/reports/payments/')
        // Download report
        const blob = new Blob([response.data], { type: 'application/pdf' })
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = 'payment-report.pdf'
        a.click()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('Error generating payment report:', error)
      } finally {
        generatingReport.value = false
      }
    }

    const generateOutstandingReport = async () => {
      generatingReport.value = true
      try {
        const response = await api.get('/finance/reports/outstanding/')
        // Download report
        const blob = new Blob([response.data], { type: 'application/pdf' })
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = 'outstanding-payments-report.pdf'
        a.click()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('Error generating outstanding report:', error)
      } finally {
        generatingReport.value = false
      }
    }

    const sendPaymentReminders = async () => {
      sendingReminders.value = true
      try {
        await api.post('/finance/send-payment-reminders/')
        successMessage.value = 'Payment reminders sent successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
      } catch (error) {
        console.error('Error sending payment reminders:', error)
      } finally {
        sendingReminders.value = false
      }
    }

    const processRefunds = async () => {
      processingRefunds.value = true
      try {
        await api.post('/finance/process-refunds/')
        successMessage.value = 'Refunds processed successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
      } catch (error) {
        console.error('Error processing refunds:', error)
      } finally {
        processingRefunds.value = false
      }
    }

    const updateFeeStructures = async () => {
      updatingFees.value = true
      try {
        await api.post('/finance/update-fee-structures/')
        successMessage.value = 'Fee structures updated successfully!'
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
      } catch (error) {
        console.error('Error updating fee structures:', error)
      } finally {
        updatingFees.value = false
      }
    }

    // Global Functions for Actions
    window.editFeeType = editFeeType
    window.deleteFeeType = deleteFeeType
    window.editFeeStructure = editFeeStructure
    window.deleteFeeStructure = deleteFeeStructure
    window.editProgramIntakeFeeStructure = editProgramIntakeFeeStructure
    window.deleteProgramIntakeFeeStructure = deleteProgramIntakeFeeStructure
    window.viewInvoice = id => console.log('View invoice:', id)
    window.sendInvoice = id => console.log('Send invoice:', id)
    window.viewPayment = id => console.log('View payment:', id)
    window.refundPayment = id => console.log('Refund payment:', id)

    // Watchers
    watch(activeTab, newTab => {
      if (newTab === 'fee-types') {
        fetchFeeTypes()
      } else if (newTab === 'fee-structures') {
        fetchFeeStructures()
      } else if (newTab === 'program-intake-fee-structures') {
        fetchProgramIntakeFeeStructures()
      } else if (newTab === 'invoices') {
        fetchInvoices()
      } else if (newTab === 'payments') {
        fetchPayments()
      }
    })

    onMounted(() => {
      fetchStats()
      fetchUniversities()
      fetchPrograms()
      fetchFeeTypesForOptions()
      fetchProgramIntakes()
      fetchFeeStructuresForOptions()
      fetchFeeTypes()
      fetchFeeStructures()
      fetchProgramIntakeFeeStructures()
      fetchInvoices()
      fetchPayments()
    })

    return {
      // State
      activeTab,
      successMessage,
      stats,

      // Fee Types
      feeTypes,
      loadingFeeTypes,
      showFeeTypeModal,
      editingFeeType,
      submittingFeeType,
      feeTypeForm,
      feeTypeFilters,

      // Fee Structures
      feeStructures,
      loadingFeeStructures,
      showFeeStructureModal,
      editingFeeStructure,
      submittingFeeStructure,
      feeStructureForm,
      feeStructureFilters,

      // Program Intake Fee Structures
      programIntakeFeeStructures,
      loadingProgramIntakeFeeStructures,
      showProgramIntakeFeeStructureModal,
      editingProgramIntakeFeeStructure,
      submittingProgramIntakeFeeStructure,
      programIntakeFeeStructureForm,
      programIntakeFeeStructureFilters,

      // Invoices
      invoices,
      loadingInvoices,
      showInvoiceModal,

      // Payments
      payments,
      loadingPayments,
      showPaymentModal,

      // Reports
      generatingReport,
      sendingReminders,
      processingRefunds,
      updatingFees,

      // Options
      universityOptions,
      programOptions,
      feeTypeOptions,
      programIntakeOptions,
      feeStructureOptions,
      statusOptions,
      mandatoryOptions,
      paymentFrequencyOptions,
      paymentTimingOptions,

      // Errors
      errors,

      // Tabs
      tabs,

      // Columns
      feeTypeColumns,
      feeStructureColumns,
      programIntakeFeeStructureColumns,
      invoiceColumns,
      paymentColumns,

      // Actions
      feeTypeActions,
      feeStructureActions,
      programIntakeFeeStructureActions,
      invoiceActions,
      paymentActions,

      // Functions
      refreshAllData,
      applyFeeTypeFilters,
      clearFeeTypeFilters,
      applyFeeStructureFilters,
      clearFeeStructureFilters,
      applyProgramIntakeFeeStructureFilters,
      clearProgramIntakeFeeStructureFilters,
      handleFeeTypeSubmit,
      handleFeeStructureSubmit,
      handleProgramIntakeFeeStructureSubmit,
      closeFeeTypeModal,
      closeFeeStructureModal,
      closeProgramIntakeFeeStructureModal,
      generateRevenueReport,
      generatePaymentReport,
      generateOutstandingReport,
      sendPaymentReminders,
      processRefunds,
      updateFeeStructures
    }
  }
}
</script>
