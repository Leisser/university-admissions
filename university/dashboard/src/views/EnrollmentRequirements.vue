<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Enrollment Requirements</h1>
        <p class="text-gray-600">Set requirements for enrollment completion</p>
      </div>
      <Button @click="showCreateModal = true"> Add Requirement </Button>
    </div>

    <!-- Filters -->
    <Card>
      <div class="p-6">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Select
            v-model="filters.program_id"
            label="Program"
            :options="programOptions"
            placeholder="All Programs"
          />
          <Select
            v-model="filters.requirement_type"
            label="Type"
            :options="requirementTypeOptions"
            placeholder="All Types"
          />
          <Select
            v-model="filters.is_mandatory"
            label="Mandatory"
            :options="mandatoryOptions"
            placeholder="All"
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
    <div
      v-if="hasActiveFilters && enrollmentRequirements.length > 0"
      class="bg-blue-50 border border-blue-200 rounded-lg p-4"
    >
      <div class="flex items-center justify-between">
        <div class="flex items-center space-x-2">
          <span class="text-sm text-blue-700">
            Showing {{ enrollmentRequirements.length }} enrollment requirement{{
              enrollmentRequirements.length !== 1 ? 's' : ''
            }}
            with active filters
          </span>
        </div>
        <Button @click="clearFilters" variant="outline" size="sm"> Clear All Filters </Button>
      </div>
    </div>

    <!-- No Results with Active Filters -->
    <div
      v-if="hasActiveFilters && enrollmentRequirements.length === 0 && !loading"
      class="bg-yellow-50 border border-yellow-200 rounded-lg p-4"
    >
      <div class="flex items-center justify-between">
        <div class="flex items-center space-x-2">
          <svg class="h-5 w-5 text-yellow-400" viewBox="0 0 20 20" fill="currentColor">
            <path
              fill-rule="evenodd"
              d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
              clip-rule="evenodd"
            />
          </svg>
          <span class="text-sm text-yellow-700">
            No enrollment requirements found with the current filters
          </span>
        </div>
        <Button @click="clearFilters" variant="outline" size="sm"> Clear All Filters </Button>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="flex items-center justify-center py-12">
      <div class="text-center">
        <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
        <p class="mt-2 text-sm text-gray-600">Loading enrollment requirements...</p>
      </div>
    </div>

    <!-- Empty State (only when no active filters) -->
    <div
      v-else-if="enrollmentRequirements.length === 0 && !hasActiveFilters"
      class="text-center py-12"
    >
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
      <h3 class="mt-2 text-sm font-medium text-gray-900">No enrollment requirements</h3>
      <p class="mt-1 text-sm text-gray-500">
        Get started by creating a new enrollment requirement.
      </p>
      <div class="mt-6">
        <Button @click="showCreateModal = true">
          <PlusIcon class="h-4 w-4 mr-2" />
          Add Requirement
        </Button>
      </div>
    </div>

    <!-- Enrollment Requirements Table -->
    <Card v-else>
      <DataTable
        :columns="columns"
        :data="enrollmentRequirements"
        :loading="loading"
        :actions="actions"
      />
    </Card>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingRequirement"
      :title="editingRequirement ? 'Edit Enrollment Requirement' : 'Add Enrollment Requirement'"
      size="lg"
      @close="closeModal"
    >
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Select
            v-model="formData.program_id"
            label="Program"
            :options="programOptions"
            placeholder="Select Program"
            :error="errors.program_id"
            required
          />

          <Select
            v-model="formData.requirement_type"
            label="Requirement Type"
            :options="requirementTypeOptions"
            placeholder="Select Type"
            :error="errors.requirement_type"
            required
          />
        </div>

        <Input
          v-model="formData.title"
          label="Requirement Title"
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

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div class="flex items-center">
            <input
              v-model="formData.is_mandatory"
              type="checkbox"
              id="is_mandatory"
              class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
            />
            <label for="is_mandatory" class="ml-2 block text-sm text-gray-900">
              Mandatory Requirement
            </label>
          </div>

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
        </div>

        <Input
          v-model="formData.deadline_days"
          type="number"
          min="0"
          label="Deadline (Days after enrollment)"
          placeholder="30"
          :error="errors.deadline_days"
        />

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
import { ref, reactive, onMounted, watch, computed } from 'vue'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Textarea from '@/components/ui/Textarea.vue'
import Select from '@/components/ui/Select.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import api from '@/services/api'

export default {
  name: 'EnrollmentRequirements',
  components: {
    Card,
    Button,
    Input,
    Textarea,
    Select,
    Modal,
    DataTable
  },
  setup() {
    const enrollmentRequirements = ref([])
    const loading = ref(true)
    const showCreateModal = ref(false)
    const editingRequirement = ref(null)
    const submitting = ref(false)
    const programOptions = ref([])

    const filters = reactive({
      program_id: '',
      requirement_type: '',
      is_mandatory: '',
      is_active: ''
    })

    const formData = reactive({
      program_id: '',
      requirement_type: '',
      title: '',
      description: '',
      is_mandatory: true,
      deadline_days: '',
      is_active: true
    })

    const errors = reactive({})

    const requirementTypeOptions = [
      { value: '', label: 'All Types' },
      { value: 'document', label: 'Document Requirement' },
      { value: 'fee', label: 'Fee Requirement' },
      { value: 'medical', label: 'Medical Requirement' },
      { value: 'academic', label: 'Academic Requirement' },
      { value: 'language', label: 'Language Requirement' },
      { value: 'orientation', label: 'Orientation Requirement' },
      { value: 'other', label: 'Other Requirement' }
    ]

    const mandatoryOptions = [
      { value: '', label: 'All' },
      { value: 'true', label: 'Mandatory' },
      { value: 'false', label: 'Optional' }
    ]

    const statusOptions = [
      { value: '', label: 'All' },
      { value: 'true', label: 'Active' },
      { value: 'false', label: 'Inactive' }
    ]

    const columns = [
      {
        key: 'program',
        header: 'Program',
        render: value => {
          if (!value) return ''
          // Remove university extension from program name
          return value.replace(/\s*\([^)]*\)$/, '').trim()
        }
      },
      {
        key: 'title',
        header: 'Title'
      },
      {
        key: 'requirement_type',
        header: 'Type',
        render: value => value.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())
      },
      {
        key: 'is_mandatory',
        header: 'Mandatory',
        render: value => `
          <span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
            value ? 'bg-red-100 text-red-800' : 'bg-green-100 text-green-800'
          }">
            ${value ? 'Yes' : 'No'}
          </span>
        `
      },
      {
        key: 'deadline_days',
        header: 'Deadline (Days)',
        render: value => (value ? `${value} days` : 'No deadline')
      },
      {
        key: 'is_active',
        header: 'Status',
        render: value => `
          <span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
            value ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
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

    const actions = requirement => `
      <div class="flex space-x-2">
        <button
          onclick="editRequirement('${requirement.id}')"
          class="text-primary-600 hover:text-primary-900"
        >
          Edit
        </button>
        <button
          onclick="deleteRequirement('${requirement.id}')"
          class="text-red-600 hover:text-red-900"
        >
          Delete
        </button>
      </div>
    `

    const fetchEnrollmentRequirements = async () => {
      loading.value = true
      try {
        const params = new URLSearchParams()
        if (filters.program_id) params.append('program', filters.program_id)
        if (filters.requirement_type) params.append('requirement_type', filters.requirement_type)
        if (filters.is_mandatory) params.append('is_mandatory', filters.is_mandatory)
        if (filters.is_active) params.append('is_active', filters.is_active)

        const response = await api.get(`/admissions/enrollment-requirements/?${params}`)
        enrollmentRequirements.value = response.data.results || response.data
        console.log('Fetched enrollment requirements:', enrollmentRequirements.value)
      } catch (error) {
        console.error('Error fetching enrollment requirements:', error)
      } finally {
        loading.value = false
      }
    }

    const fetchPrograms = async () => {
      try {
        const response = await api.get('/admissions/programs/')
        const programs = response.data.results || response.data
        programOptions.value = programs.map(program => ({
          value: program.id,
          label: program.name
        }))
      } catch (error) {
        console.error('Error fetching programs:', error)
      }
    }

    const applyFilters = () => {
      fetchEnrollmentRequirements()
    }

    const clearFilters = () => {
      filters.program_id = ''
      filters.requirement_type = ''
      filters.is_mandatory = ''
      filters.is_active = ''
      fetchEnrollmentRequirements()
    }

    // Computed property to check if any filters are active
    const hasActiveFilters = computed(() => {
      return (
        filters.program_id || filters.requirement_type || filters.is_mandatory || filters.is_active
      )
    })

    // Watch for filter changes and automatically apply them
    watch(
      filters,
      () => {
        fetchEnrollmentRequirements()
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
        if (!submitData.deadline_days) delete submitData.deadline_days

        const url = editingRequirement.value
          ? `/admissions/enrollment-requirements/${editingRequirement.value.id}/`
          : '/admissions/enrollment-requirements/'
        const method = editingRequirement.value ? 'PUT' : 'POST'

        const response = await api({
          method,
          url,
          data: submitData
        })

        if (response.status === 200 || response.status === 201) {
          closeModal()
          fetchEnrollmentRequirements()
        }
      } catch (error) {
        if (error.response?.data) {
          Object.assign(errors, error.response.data)
        }
      } finally {
        submitting.value = false
      }
    }

    const closeModal = () => {
      showCreateModal.value = false
      editingRequirement.value = null
      Object.keys(formData).forEach(key => {
        if (key === 'is_mandatory' || key === 'is_active') {
          formData[key] = true
        } else {
          formData[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editRequirement = id => {
      const requirement = enrollmentRequirements.value.find(r => r.id === id)
      if (requirement) {
        editingRequirement.value = requirement
        formData.program_id = requirement.program_id || requirement.program?.id
        formData.requirement_type = requirement.requirement_type || ''
        formData.title = requirement.title || ''
        formData.description = requirement.description || ''
        formData.is_mandatory = requirement.is_mandatory !== false
        formData.deadline_days = requirement.deadline_days || ''
        formData.is_active = requirement.is_active !== false
        showCreateModal.value = true
      }
    }

    const deleteRequirement = async id => {
      if (confirm('Are you sure you want to delete this requirement?')) {
        try {
          await api.delete(`/admissions/enrollment-requirements/${id}/`)
          fetchEnrollmentRequirements()
        } catch (error) {
          console.error('Error deleting requirement:', error)
        }
      }
    }

    // Make functions available globally for inline onclick handlers
    window.editRequirement = editRequirement
    window.deleteRequirement = deleteRequirement

    onMounted(() => {
      fetchEnrollmentRequirements()
      fetchPrograms()
    })

    return {
      enrollmentRequirements,
      loading,
      showCreateModal,
      editingRequirement,
      submitting,
      programOptions,
      filters,
      formData,
      errors,
      requirementTypeOptions,
      mandatoryOptions,
      statusOptions,
      columns,
      actions,
      applyFilters,
      clearFilters,
      hasActiveFilters,
      handleSubmit,
      closeModal
    }
  }
}
</script>
