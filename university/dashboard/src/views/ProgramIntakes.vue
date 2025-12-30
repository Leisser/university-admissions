<template>
  <div class="space-y-6">
    <!-- Success Message -->
    <div v-if="successMessage" class="bg-green-50 border border-green-200 rounded-md p-4">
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
          <p class="text-sm font-medium text-green-800">
            {{ successMessage }}
          </p>
        </div>
      </div>
    </div>

    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Program Intakes</h1>
        <p class="text-gray-600">Link programs to intakes and manage capacity</p>
      </div>
      <div class="flex space-x-3">
        <Button variant="secondary" @click="fetchProgramIntakes" :loading="loading">
          Refresh
        </Button>
        <Button @click="showCreateModal = true"> Link Program to Intake </Button>
      </div>
    </div>

    <!-- Filters -->
    <Card>
      <div class="p-6">
        <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Select
            v-model="filters.program_id"
            label="Program"
            :options="programOptions"
            placeholder="All Programs"
          />
          <Select
            v-model="filters.intake_id"
            label="Intake"
            :options="intakeOptions"
            placeholder="All Intakes"
          />
          <Select
            v-model="filters.is_active"
            label="Status"
            :options="statusOptions"
            placeholder="All Status"
          />
          <div class="flex items-end">
            <Button @click="applyFilters" class="w-full"> Apply Filters </Button>
          </div>
        </div>
      </div>
    </Card>

    <!-- Program Intakes Table -->
    <Card>
      <div class="p-6">
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-lg font-medium text-gray-900">Program Intakes</h2>
          <div class="text-sm text-gray-500">
            {{ programIntakes.length }} intake{{ programIntakes.length !== 1 ? 's' : '' }}
          </div>
        </div>

        <!-- Loading State -->
        <div v-if="loading" class="flex items-center justify-center py-8">
          <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          <span class="ml-2 text-gray-600">Loading program intakes...</span>
        </div>

        <!-- Empty State -->
        <div v-else-if="programIntakes.length === 0" class="text-center py-12">
          <div class="mx-auto h-12 w-12 text-gray-400">
            <svg fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"
              />
            </svg>
          </div>
          <h3 class="mt-2 text-sm font-medium text-gray-900">No program intakes</h3>
          <p class="mt-1 text-sm text-gray-500">Get started by linking a program to an intake.</p>
          <div class="mt-6">
            <Button @click="showCreateModal = true"> Link Program to Intake </Button>
          </div>
        </div>

        <!-- Program Intakes Table -->
        <DataTable
          v-else
          :columns="columns"
          :data="programIntakes"
          :loading="loading"
          :actions="actions"
        />
      </div>
    </Card>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingProgramIntake"
      :title="editingProgramIntake ? 'Edit Program Intake' : 'Link Program to Intake'"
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
            v-model="formData.intake_id"
            label="Intake"
            :options="intakeOptions"
            placeholder="Select Intake"
            :error="errors.intake_id"
            required
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.max_capacity"
            type="number"
            label="Maximum Capacity"
            placeholder="100"
            :error="errors.max_capacity"
            required
          />

          <Input
            v-model="formData.current_enrollment"
            type="number"
            label="Current Enrollment"
            placeholder="0"
            :error="errors.current_enrollment"
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.application_fee"
            type="number"
            step="0.01"
            label="Application Fee Override"
            placeholder="Leave empty to use program default"
            :error="errors.application_fee"
          />

          <Input
            v-model="formData.tuition_fee"
            type="number"
            step="0.01"
            label="Tuition Fee Override"
            placeholder="Leave empty to use program default"
            :error="errors.tuition_fee"
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div class="flex items-center">
            <input
              v-model="formData.is_active"
              type="checkbox"
              id="is_active"
              class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
            />
            <label for="is_active" class="ml-2 block text-sm text-gray-900">
              Active Program Intake
            </label>
          </div>

          <div class="flex items-center">
            <input
              v-model="formData.is_accepting_applications"
              type="checkbox"
              id="is_accepting_applications"
              class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
            />
            <label for="is_accepting_applications" class="ml-2 block text-sm text-gray-900">
              Accepting Applications
            </label>
          </div>
        </div>

        <Textarea
          v-model="formData.notes"
          label="Notes"
          placeholder="Enter any additional notes"
          :error="errors.notes"
        />

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeModal"> Cancel </Button>
          <Button type="submit" :loading="submitting">
            {{ editingProgramIntake ? 'Update' : 'Create' }} Program Intake
          </Button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Textarea from '@/components/ui/Textarea.vue'
import Select from '@/components/ui/Select.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import api from '@/services/api'

export default {
  name: 'ProgramIntakes',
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
    const programIntakes = ref([])
    const loading = ref(true)
    const showCreateModal = ref(false)
    const editingProgramIntake = ref(null)
    const submitting = ref(false)
    const programOptions = ref([])
    const intakeOptions = ref([])
    const successMessage = ref('')

    const filters = reactive({
      program_id: '',
      intake_id: '',
      is_active: ''
    })

    const formData = reactive({
      program_id: '',
      intake_id: '',
      max_capacity: 100,
      current_enrollment: 0,
      application_fee: '',
      tuition_fee: '',
      is_active: true,
      is_accepting_applications: true,
      notes: ''
    })

    const errors = reactive({})

    const statusOptions = [
      { value: '', label: 'All Status' },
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
        key: 'intake',
        header: 'Intake',
        render: value => {
          if (!value) return ''
          // Remove university extension from intake name
          return value.replace(/\s*\([^)]*\)$/, '').trim()
        }
      },
      {
        key: 'max_capacity',
        header: 'Max Capacity'
      },
      {
        key: 'current_enrollment',
        header: 'Current Enrollment'
      },
      {
        key: 'enrollment_percentage',
        header: 'Enrollment %',
        render: value => (value !== null && value !== undefined ? `${value.toFixed(1)}%` : '0.0%')
      },
      {
        key: 'application_fee',
        header: 'App Fee',
        render: value =>
          value && value !== null ? `$${parseFloat(value).toLocaleString()}` : 'Program Default'
      },
      {
        key: 'tuition_fee',
        header: 'Tuition Fee',
        render: value =>
          value && value !== null ? `$${parseFloat(value).toLocaleString()}` : 'Program Default'
      },
      {
        key: 'is_accepting_applications',
        header: 'Accepting Apps',
        render: value => `
          <span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
            value ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
          }">
            ${value ? 'Yes' : 'No'}
          </span>
        `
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
      }
    ]

    const actions = programIntake => `
      <div class="flex space-x-2">
        <button
          onclick="editProgramIntake('${programIntake.id}')"
          class="text-primary-600 hover:text-primary-900"
        >
          Edit
        </button>
        <button
          onclick="deleteProgramIntake('${programIntake.id}')"
          class="text-red-600 hover:text-red-900"
        >
          Delete
        </button>
      </div>
    `

    const fetchProgramIntakes = async () => {
      loading.value = true
      console.log('Fetching program intakes...')
      try {
        const params = new URLSearchParams()
        if (filters.program_id) params.append('program', filters.program_id)
        if (filters.intake_id) params.append('intake', filters.intake_id)
        if (filters.is_active) params.append('is_active', filters.is_active)

        const url = `/admissions/program-intakes/?${params}`
        console.log('Fetching from URL:', url)

        const response = await api.get(url)
        console.log('Program intakes response:', response)
        console.log('Response data:', response.data)

        if (response.data && (response.data.results || Array.isArray(response.data))) {
          programIntakes.value = response.data.results || response.data
          console.log('Program intakes data:', programIntakes.value)
          console.log('Program intakes count:', programIntakes.value.length)

          // Debug: Log the first item's structure
          if (programIntakes.value.length > 0) {
            console.log('First program intake structure:', programIntakes.value[0])
            console.log('Available keys:', Object.keys(programIntakes.value[0]))
          }
        } else {
          console.log('No valid data found, setting empty array')
          programIntakes.value = []
        }
      } catch (error) {
        console.error('Error fetching program intakes:', error)
        console.error('Error response:', error.response)
        programIntakes.value = []

        // Show user-friendly error message
        if (error.response?.status === 401) {
          console.error('Authentication error - user may need to log in again')
        } else if (error.response?.status === 403) {
          console.error('Permission error - user may not have access to program intakes')
        } else {
          console.error('Network or server error')
        }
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

    const fetchIntakes = async () => {
      try {
        const response = await api.get('/admissions/intakes/')
        const intakes = response.data.results || response.data
        intakeOptions.value = intakes.map(intake => ({
          value: intake.id,
          label: intake.name
        }))
      } catch (error) {
        console.error('Error fetching intakes:', error)
      }
    }

    const applyFilters = () => {
      fetchProgramIntakes()
    }

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        const url = editingProgramIntake.value
          ? `/admissions/program-intakes/${editingProgramIntake.value.id}/`
          : '/admissions/program-intakes/'
        const method = editingProgramIntake.value ? 'PUT' : 'POST'

        const response = await api({
          method,
          url,
          data: formData
        })

        if (response.status === 200 || response.status === 201) {
          closeModal()
          fetchProgramIntakes()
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
      editingProgramIntake.value = null
      Object.keys(formData).forEach(key => {
        if (key === 'is_active' || key === 'is_accepting_applications') {
          formData[key] = true
        } else if (key === 'max_capacity') {
          formData[key] = 100
        } else if (key === 'current_enrollment') {
          formData[key] = 0
        } else {
          formData[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editProgramIntake = id => {
      const programIntake = programIntakes.value.find(pi => pi.id === id)
      if (programIntake) {
        editingProgramIntake.value = programIntake
        formData.program_id = programIntake.program_id || programIntake.program?.id
        formData.intake_id = programIntake.intake_id || programIntake.intake?.id
        formData.max_capacity = programIntake.max_capacity || 100
        formData.current_enrollment = programIntake.current_enrollment || 0
        formData.application_fee = programIntake.application_fee || ''
        formData.tuition_fee = programIntake.tuition_fee || ''
        formData.is_active = programIntake.is_active !== false
        formData.is_accepting_applications = programIntake.is_accepting_applications !== false
        formData.notes = programIntake.notes || ''
        showCreateModal.value = true
      }
    }

    const deleteProgramIntake = async id => {
      if (confirm('Are you sure you want to delete this program intake?')) {
        try {
          await api.delete(`/admissions/program-intakes/${id}/`)
          fetchProgramIntakes()
        } catch (error) {
          console.error('Error deleting program intake:', error)
        }
      }
    }

    // Make functions available globally for inline onclick handlers
    window.editProgramIntake = editProgramIntake
    window.deleteProgramIntake = deleteProgramIntake

    onMounted(() => {
      console.log('ProgramIntakes component mounted')
      fetchProgramIntakes()
      fetchPrograms()
      fetchIntakes()
    })

    return {
      programIntakes,
      loading,
      showCreateModal,
      editingProgramIntake,
      submitting,
      programOptions,
      intakeOptions,
      filters,
      formData,
      errors,
      statusOptions,
      columns,
      actions,
      successMessage,
      fetchProgramIntakes,
      fetchPrograms,
      fetchIntakes,
      applyFilters,
      handleSubmit,
      closeModal,
      editProgramIntake,
      deleteProgramIntake
    }
  }
}
</script>
