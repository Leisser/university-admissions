<template>
  <div key="minimum-reporting-requirements" class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Minimum Reporting Requirements</h1>
        <p class="text-gray-600">Manage requirements students must meet to report for intakes</p>
      </div>
      <div class="flex items-center space-x-3">
        <Button @click="refreshData" variant="outline" size="sm">
          <ArrowPathIcon class="h-4 w-4 mr-2" />
          Refresh
        </Button>
        <Button @click="showCreateModal = true">
          <PlusIcon class="h-4 w-4 mr-2" />
          Add Requirement
        </Button>
      </div>
    </div>

    <!-- Success Message -->
    <div v-if="successMessage" class="bg-green-50 border border-green-200 rounded-lg p-4">
      <div class="flex">
        <div class="flex-shrink-0">
          <svg class="h-5 w-5 text-green-400" viewBox="0 0 20 20" fill="currentColor">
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

    <!-- Filters -->
    <Card>
      <div class="p-6">
        <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Select
            v-model="filters.program_intake_id"
            label="Program Intake"
            :options="programIntakeOptions"
            placeholder="All Program Intakes"
          />
          <Select
            v-model="filters.category"
            label="Category"
            :options="categoryOptions"
            placeholder="All Categories"
          />
          <Select
            v-model="filters.is_active"
            label="Status"
            :options="statusOptions"
            placeholder="All"
          />
          <div class="flex items-end gap-2">
            <Button @click="applyFilters" class="flex-1"> Apply Filters </Button>
            <Button @click="clearFilters" variant="outline" class="flex-1"> Clear Filters </Button>
          </div>
        </div>
      </div>
    </Card>

    <!-- Filter Results Summary -->
    <div v-if="hasActiveFilters" class="bg-blue-50 border border-blue-200 rounded-lg p-4">
      <div class="flex items-center justify-between">
        <div class="flex items-center space-x-2">
          <span class="text-sm text-blue-700">
            Showing {{ minimumReportingRequirements.length }} reporting requirement{{
              minimumReportingRequirements.length !== 1 ? 's' : ''
            }}
            with active filters
          </span>
        </div>
        <Button @click="clearFilters" variant="outline" size="sm"> Clear All Filters </Button>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="flex items-center justify-center py-12">
      <div class="text-center">
        <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
        <p class="mt-2 text-sm text-gray-600">Loading reporting requirements...</p>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else-if="minimumReportingRequirements.length === 0" class="text-center py-12">
      <div class="mx-auto h-12 w-12 text-gray-400">
        <svg fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
          />
        </svg>
      </div>
      <h3 class="mt-2 text-sm font-medium text-gray-900">No reporting requirements</h3>
      <p class="mt-1 text-sm text-gray-500">Get started by creating a new reporting requirement.</p>
      <div class="mt-6">
        <Button @click="showCreateModal = true">
          <PlusIcon class="h-4 w-4 mr-2" />
          Add Requirement
        </Button>
      </div>
    </div>

    <!-- Minimum Reporting Requirements Table -->
    <Card v-else>
      <DataTable
        :columns="columns"
        :data="minimumReportingRequirements"
        :loading="loading"
        :actions="actions"
      />
    </Card>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingRequirement"
      :title="editingRequirement ? 'Edit Reporting Requirement' : 'Add Reporting Requirement'"
      @close="closeModal"
    >
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <Select
          v-model="formData.program_intake_id"
          label="Program Intake"
          :options="programIntakeOptions"
          placeholder="Select Program Intake"
          :error="errors.program_intake_id"
          required
        />

        <Input
          v-model="formData.title"
          label="Title"
          placeholder="e.g., Medical Certificate"
          :error="errors.title"
          required
        />

        <Textarea
          v-model="formData.description"
          label="Description"
          placeholder="Detailed description of the requirement"
          :error="errors.description"
          required
        />

        <Select
          v-model="formData.category"
          label="Category"
          :options="categoryOptions"
          placeholder="Select Category"
          :error="errors.category"
          required
        />

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.deadline_date"
            type="date"
            label="Deadline Date"
            :error="errors.deadline_date"
          />

          <div class="flex items-center space-x-4">
            <div class="flex items-center">
              <input
                v-model="formData.can_report_without"
                type="checkbox"
                id="can_report_without"
                class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
              />
              <label for="can_report_without" class="ml-2 block text-sm text-gray-900">
                Can Report Without
              </label>
            </div>

            <div class="flex items-center">
              <input
                v-model="formData.auto_approve"
                type="checkbox"
                id="auto_approve"
                class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
              />
              <label for="auto_approve" class="ml-2 block text-sm text-gray-900">
                Auto Approve
              </label>
            </div>
          </div>
        </div>

        <div class="flex items-center">
          <input
            v-model="formData.requires_manual_verification"
            type="checkbox"
            id="requires_manual_verification"
            class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label for="requires_manual_verification" class="ml-2 block text-sm text-gray-900">
            Requires Manual Verification
          </label>
        </div>

        <Input
          v-model="formData.verified_by_role"
          label="Verified By Role"
          placeholder="e.g., medical_officer"
          :error="errors.verified_by_role"
        />

        <Textarea
          v-model="formData.instructions"
          label="Instructions for Students"
          placeholder="Instructions for students on how to complete this requirement"
          :error="errors.instructions"
        />

        <Textarea
          v-model="formData.notes"
          label="Internal Notes"
          placeholder="Internal notes for staff"
          :error="errors.notes"
        />

        <div class="flex items-center">
          <input
            v-model="formData.is_active"
            type="checkbox"
            id="is_active"
            class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label for="is_active" class="ml-2 block text-sm text-gray-900">
            Active Requirement
          </label>
        </div>

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeModal"> Cancel </Button>
          <Button type="submit" :loading="submitting">
            {{ editingRequirement ? 'Update' : 'Create' }} Requirement
          </Button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, onMounted, onUnmounted, watch, computed } from 'vue'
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
  name: 'MinimumReportingRequirements',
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
    const minimumReportingRequirements = ref([])
    const loading = ref(true)
    const showCreateModal = ref(false)
    const editingRequirement = ref(null)
    const submitting = ref(false)
    const programIntakeOptions = ref([])
    const successMessage = ref('')

    const filters = reactive({
      program_intake_id: '',
      category: '',
      is_active: ''
    })

    const formData = reactive({
      program_intake_id: '',
      title: '',
      description: '',
      category: '',
      deadline_date: '',
      can_report_without: false,
      auto_approve: false,
      requires_manual_verification: true,
      verified_by_role: '',
      instructions: '',
      notes: '',
      is_active: true
    })

    const errors = reactive({})

    const categoryOptions = [
      { value: '', label: 'All Categories' },
      { value: 'documents', label: 'Document Requirements' },
      { value: 'fees', label: 'Fee Requirements' },
      { value: 'medical', label: 'Medical Requirements' },
      { value: 'accommodation', label: 'Accommodation Requirements' },
      { value: 'orientation', label: 'Orientation Requirements' },
      { value: 'registration', label: 'Registration Requirements' },
      { value: 'other', label: 'Other Requirements' }
    ]

    const statusOptions = [
      { value: '', label: 'All' },
      { value: 'true', label: 'Active' },
      { value: 'false', label: 'Inactive' }
    ]

    const columns = [
      {
        key: 'program_intake',
        header: 'Program Intake',
        render: value => {
          if (!value) return ''
          // Remove university extension from program intake name
          return value.replace(/\s*\([^)]*\)$/, '').trim()
        }
      },
      {
        key: 'title',
        header: 'Title'
      },
      {
        key: 'category',
        header: 'Category',
        render: value => value.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())
      },
      {
        key: 'deadline_date',
        header: 'Deadline',
        render: value => (value ? new Date(value).toLocaleDateString() : '-')
      },
      {
        key: 'can_report_without',
        header: 'Can Report Without',
        render: value => `
          <span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
            value ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
          }">
            ${value ? 'Yes' : 'No'}
          </span>
        `
      },
      {
        key: 'requires_manual_verification',
        header: 'Manual Verification',
        render: value => `
          <span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
            value ? 'bg-yellow-100 text-yellow-800' : 'bg-green-100 text-green-800'
          }">
            ${value ? 'Required' : 'Not Required'}
          </span>
        `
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

    const actions = row => `
      <div class="flex items-center space-x-2">
        <button
          onclick="window.editRequirement('${row.id}')"
          class="text-primary-600 hover:text-primary-900 text-sm font-medium"
        >
          Edit
        </button>
        <button
          onclick="window.deleteRequirement('${row.id}')"
          class="text-red-600 hover:text-red-900 text-sm font-medium"
        >
          Delete
        </button>
      </div>
    `

    const fetchMinimumReportingRequirements = async () => {
      loading.value = true
      try {
        const params = new URLSearchParams()
        if (filters.program_intake_id) params.append('program_intake', filters.program_intake_id)
        if (filters.category) params.append('category', filters.category)
        if (filters.is_active) params.append('is_active', filters.is_active)

        const response = await api.get(`/admissions/minimum-reporting-requirements/?${params}`)
        minimumReportingRequirements.value = response.data.results || response.data
        console.log('Fetched minimum reporting requirements:', minimumReportingRequirements.value)
      } catch (error) {
        console.error('Error fetching minimum reporting requirements:', error)
      } finally {
        loading.value = false
      }
    }

    const fetchProgramIntakes = async () => {
      try {
        const response = await api.get('/admissions/program-intakes/')
        const programIntakes = response.data.results || response.data
        programIntakeOptions.value = programIntakes.map(pi => ({
          value: pi.id,
          label: `${pi.program} - ${pi.intake}`.replace(/\s*\([^)]*\)$/, '').trim()
        }))
      } catch (error) {
        console.error('Error fetching program intakes:', error)
      }
    }

    const applyFilters = () => {
      fetchMinimumReportingRequirements()
    }

    const clearFilters = () => {
      filters.program_intake_id = ''
      filters.category = ''
      filters.is_active = ''
      fetchMinimumReportingRequirements()
    }

    // Computed property to check if any filters are active
    const hasActiveFilters = computed(() => {
      return filters.program_intake_id || filters.category || filters.is_active
    })

    // Watch for filter changes and automatically apply them
    watch(
      filters,
      () => {
        fetchMinimumReportingRequirements()
      },
      { deep: true }
    )

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        // Prepare data for submission
        const submitData = { ...formData }

        // Clean up empty values
        if (!submitData.deadline_date) delete submitData.deadline_date
        if (!submitData.verified_by_role) delete submitData.verified_by_role
        if (!submitData.instructions) delete submitData.instructions
        if (!submitData.notes) delete submitData.notes

        const url = editingRequirement.value
          ? `/admissions/minimum-reporting-requirements/${editingRequirement.value.id}/`
          : '/admissions/minimum-reporting-requirements/'
        const method = editingRequirement.value ? 'PUT' : 'POST'

        console.log('Submitting minimum reporting requirement data:', submitData)

        const response = await api({
          method,
          url,
          data: submitData
        })

        if (response.status === 200 || response.status === 201) {
          successMessage.value = editingRequirement.value
            ? 'Reporting requirement updated successfully!'
            : 'Reporting requirement created successfully!'
          closeModal()
          fetchMinimumReportingRequirements()
          setTimeout(() => {
            successMessage.value = ''
          }, 5000)
        }
      } catch (error) {
        if (error.response?.data) {
          Object.assign(errors, error.response.data)
        }
        console.error('Error submitting minimum reporting requirement:', error)
      } finally {
        submitting.value = false
      }
    }

    const closeModal = () => {
      showCreateModal.value = false
      editingRequirement.value = null
      Object.keys(formData).forEach(key => {
        if (
          key === 'can_report_without' ||
          key === 'auto_approve' ||
          key === 'requires_manual_verification' ||
          key === 'is_active'
        ) {
          formData[key] = key === 'requires_manual_verification' ? true : false
        } else {
          formData[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editRequirement = id => {
      const requirement = minimumReportingRequirements.value.find(r => r.id === id)
      if (requirement) {
        editingRequirement.value = requirement
        Object.keys(formData).forEach(key => {
          if (requirement[key] !== undefined) {
            formData[key] = requirement[key]
          }
        })
        showCreateModal.value = true
      }
    }

    const deleteRequirement = async id => {
      if (confirm('Are you sure you want to delete this reporting requirement?')) {
        try {
          await api.delete(`/admissions/minimum-reporting-requirements/${id}/`)
          successMessage.value = 'Reporting requirement deleted successfully!'
          fetchMinimumReportingRequirements()
          setTimeout(() => {
            successMessage.value = ''
          }, 5000)
        } catch (error) {
          console.error('Error deleting reporting requirement:', error)
        }
      }
    }

    const refreshData = () => {
      fetchMinimumReportingRequirements()
      fetchProgramIntakes()
    }

    // Clean up global functions on unmount
    const cleanup = () => {
      try {
        if (window.editRequirement) delete window.editRequirement
        if (window.deleteRequirement) delete window.deleteRequirement
      } catch (error) {
        console.warn('Could not cleanup global functions:', error)
      }
    }

    // Make functions available globally for inline onclick handlers
    try {
      window.editRequirement = editRequirement
      window.deleteRequirement = deleteRequirement
    } catch (error) {
      console.warn('Could not assign global functions:', error)
    }

    onMounted(() => {
      fetchMinimumReportingRequirements()
      fetchProgramIntakes()
    })

    onUnmounted(() => {
      cleanup()
    })

    return {
      minimumReportingRequirements,
      loading,
      showCreateModal,
      editingRequirement,
      submitting,
      programIntakeOptions,
      successMessage,
      filters,
      formData,
      errors,
      categoryOptions,
      statusOptions,
      columns,
      actions,
      applyFilters,
      clearFilters,
      hasActiveFilters,
      handleSubmit,
      closeModal,
      refreshData
    }
  }
}
</script>
