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
        <h1 class="text-2xl font-bold text-gray-900">Program Management</h1>
        <p class="text-gray-600">Manage academic programs and their requirements</p>
      </div>
      <div class="flex space-x-3">
        <Button variant="secondary" @click="fetchPrograms" :loading="loading"> Refresh </Button>
        <Button @click="showCreateModal = true"> Create Program </Button>
      </div>
    </div>

    <!-- Filters -->
    <Card>
      <div class="p-6">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-lg font-medium text-gray-900">Filters</h3>
          <Button variant="secondary" size="sm" @click="clearFilters"> Clear All </Button>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          <!-- Search -->
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Search</label>
            <Input v-model="filters.search" placeholder="Search programs..." class="w-full" />
          </div>

          <!-- Degree Type -->
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Degree Type</label>
            <Select
              v-model="filters.degree_type"
              :options="[{ value: '', label: 'All Types' }, ...degreeTypeOptions]"
              placeholder="Select degree type"
            />
          </div>

          <!-- Study Mode -->
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Study Mode</label>
            <Select
              v-model="filters.study_mode"
              :options="[{ value: '', label: 'All Modes' }, ...studyModeOptions]"
              placeholder="Select study mode"
            />
          </div>

          <!-- Status -->
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Status</label>
            <Select
              v-model="filters.is_active"
              :options="[
                { value: '', label: 'All Status' },
                { value: 'true', label: 'Active' },
                { value: 'false', label: 'Inactive' }
              ]"
              placeholder="Select status"
            />
          </div>
        </div>

        <!-- Quick Filters -->
        <div class="mt-4 flex flex-wrap gap-2">
          <span class="text-sm font-medium text-gray-700 mr-2">Quick filters:</span>
          <button
            @click="filters.is_active = filters.is_active === 'true' ? '' : 'true'"
            :class="[
              'px-3 py-1 text-xs rounded-full border transition-colors',
              filters.is_active === 'true'
                ? 'bg-green-100 text-green-800 border-green-200'
                : 'bg-gray-100 text-gray-600 border-gray-200 hover:bg-gray-200'
            ]"
          >
            Active Only
          </button>
          <button
            @click="filters.is_active = filters.is_active === 'false' ? '' : 'false'"
            :class="[
              'px-3 py-1 text-xs rounded-full border transition-colors',
              filters.is_active === 'false'
                ? 'bg-red-100 text-red-800 border-red-200'
                : 'bg-gray-100 text-gray-600 border-gray-200 hover:bg-gray-200'
            ]"
          >
            Inactive Only
          </button>
          <button
            @click="filters.study_mode = filters.study_mode === 'full_time' ? '' : 'full_time'"
            :class="[
              'px-3 py-1 text-xs rounded-full border transition-colors',
              filters.study_mode === 'full_time'
                ? 'bg-blue-100 text-blue-800 border-blue-200'
                : 'bg-gray-100 text-gray-600 border-gray-200 hover:bg-gray-200'
            ]"
          >
            Full Time
          </button>
          <button
            @click="filters.study_mode = filters.study_mode === 'part_time' ? '' : 'part_time'"
            :class="[
              'px-3 py-1 text-xs rounded-full border transition-colors',
              filters.study_mode === 'part_time'
                ? 'bg-purple-100 text-purple-800 border-purple-200'
                : 'bg-gray-100 text-gray-600 border-gray-200 hover:bg-gray-200'
            ]"
          >
            Part Time
          </button>
        </div>

        <!-- Filter Results Summary -->
        <div class="mt-4 flex items-center justify-between text-sm text-gray-600">
          <span> Showing {{ filteredPrograms.length }} of {{ programs.length }} programs </span>
          <span v-if="filteredPrograms.length !== programs.length" class="text-primary-600">
            {{ programs.length - filteredPrograms.length }} filtered out
          </span>
        </div>
      </div>
    </Card>

    <!-- Programs Table -->
    <Card>
      <div class="p-6">
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-lg font-medium text-gray-900">Programs</h2>
          <div class="text-sm text-gray-500">
            {{ filteredPrograms.length }} program{{ filteredPrograms.length !== 1 ? 's' : '' }}
            <span v-if="filteredPrograms.length !== programs.length" class="text-primary-600">
              (filtered from {{ programs.length }})
            </span>
          </div>
        </div>

        <!-- Loading State -->
        <div v-if="loading" class="flex items-center justify-center py-8">
          <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          <span class="ml-2 text-gray-600">Loading programs...</span>
        </div>

        <!-- Empty State -->
        <div v-else-if="programs.length === 0" class="text-center py-12">
          <div class="mx-auto h-12 w-12 text-gray-400">
            <svg fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"
              />
            </svg>
          </div>
          <h3 class="mt-2 text-sm font-medium text-gray-900">No programs</h3>
          <p class="mt-1 text-sm text-gray-500">Get started by creating a new program.</p>
          <div class="mt-6">
            <Button @click="showCreateModal = true"> Create Program </Button>
          </div>
        </div>

        <!-- No Results State -->
        <div
          v-else-if="filteredPrograms.length === 0 && programs.length > 0"
          class="text-center py-12"
        >
          <div class="mx-auto h-12 w-12 text-gray-400">
            <svg fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
              />
            </svg>
          </div>
          <h3 class="mt-2 text-sm font-medium text-gray-900">No programs found</h3>
          <p class="mt-1 text-sm text-gray-500">Try adjusting your filters to see more results.</p>
          <div class="mt-6">
            <Button variant="secondary" @click="clearFilters"> Clear Filters </Button>
          </div>
        </div>

        <!-- Programs Table -->
        <DataTable
          v-else
          :columns="columns"
          :data="filteredPrograms"
          :loading="loading"
          :actions="actions"
        />
      </div>
    </Card>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingProgram"
      :title="editingProgram ? 'Edit Program' : 'Create Program'"
      size="lg"
      @close="closeModal"
    >
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.name"
            label="Program Name"
            placeholder="e.g., Bachelor of Computer Science"
            :error="errors.name"
            required
          />

          <Input
            v-model="formData.code"
            label="Program Code"
            placeholder="e.g., BCS"
            :error="errors.code"
            required
          />

          <Select
            v-model="formData.university_id"
            label="University Branch"
            :options="universityOptions"
            placeholder="Select University Branch"
            :error="errors.university_id"
            required
          />

          <Select
            v-model="formData.degree_type"
            label="Degree Type"
            :options="degreeTypeOptions"
            placeholder="Select Degree Type"
            :error="errors.degree_type"
            required
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.duration_years"
            type="number"
            step="0.5"
            label="Duration (Years)"
            placeholder="4"
            :error="errors.duration_years"
            required
          />

          <Select
            v-model="formData.study_mode"
            label="Study Mode"
            :options="studyModeOptions"
            placeholder="Select Study Mode"
            :error="errors.study_mode"
            required
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.tuition_fee"
            type="number"
            step="0.01"
            label="Tuition Fee"
            placeholder="15000.00"
            :error="errors.tuition_fee"
          />

          <Input
            v-model="formData.application_fee"
            type="number"
            step="0.01"
            label="Application Fee"
            placeholder="100.00"
            :error="errors.application_fee"
          />
        </div>

        <Textarea
          v-model="formData.description"
          label="Description"
          placeholder="Enter program description"
          :error="errors.description"
        />

        <Textarea
          v-model="formData.requirements"
          label="General Requirements"
          placeholder="Enter general admission requirements"
          :error="errors.requirements"
        />

        <div class="flex items-center">
          <input
            v-model="formData.is_active"
            type="checkbox"
            id="is_active"
            class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label for="is_active" class="ml-2 block text-sm text-gray-900"> Active Program </label>
        </div>

        <!-- Error Display -->
        <div
          v-if="Object.keys(errors).length > 0"
          class="bg-red-50 border border-red-200 rounded-md p-4"
        >
          <div class="flex">
            <div class="flex-shrink-0">
              <svg class="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
                <path
                  fill-rule="evenodd"
                  d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                  clip-rule="evenodd"
                />
              </svg>
            </div>
            <div class="ml-3">
              <h3 class="text-sm font-medium text-red-800">Please fix the following errors:</h3>
              <div class="mt-2 text-sm text-red-700">
                <ul class="list-disc list-inside space-y-1">
                  <li v-for="(error, field) in errors" :key="field">
                    {{ Array.isArray(error) ? error[0] : error }}
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </div>

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeModal" :disabled="submitting"> Cancel </Button>
          <Button type="submit" :loading="submitting">
            {{ editingProgram ? 'Update' : 'Create' }} Program
          </Button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, onMounted, watch } from 'vue'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Textarea from '@/components/ui/Textarea.vue'
import Select from '@/components/ui/Select.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import api from '@/services/api'

export default {
  name: 'Programs',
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
    const programs = ref([])
    const filteredPrograms = ref([])
    const loading = ref(true)
    const showCreateModal = ref(false)
    const editingProgram = ref(null)
    const submitting = ref(false)
    const universityOptions = ref([])
    const successMessage = ref('')

    // Filter states
    const filters = reactive({
      search: '',
      degree_type: '',
      study_mode: '',
      is_active: ''
    })

    const formData = reactive({
      name: '',
      code: '',
      university_id: '',
      degree_type: '',
      study_mode: '',
      duration_years: '',
      description: '',
      requirements: '',
      tuition_fee: '',
      application_fee: '',
      is_active: true
    })

    const errors = reactive({})

    const degreeTypeOptions = [
      { value: 'certificate', label: 'Certificate' },
      { value: 'diploma', label: 'Diploma' },
      { value: 'bachelor', label: 'Bachelor' },
      { value: 'master', label: 'Master' },
      { value: 'phd', label: 'PhD' },
      { value: 'postgraduate', label: 'Postgraduate' }
    ]

    const studyModeOptions = [
      { value: 'full_time', label: 'Full Time' },
      { value: 'part_time', label: 'Part Time' },
      { value: 'online', label: 'Online' },
      { value: 'hybrid', label: 'Hybrid' }
    ]

    const columns = [
      {
        key: 'name',
        header: 'Program Name'
      },
      {
        key: 'code',
        header: 'Code'
      },
      {
        key: 'degree_type',
        header: 'Degree Type',
        render: value => value.charAt(0).toUpperCase() + value.slice(1)
      },
      {
        key: 'study_mode',
        header: 'Study Mode',
        render: value => value.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())
      },
      {
        key: 'duration_years',
        header: 'Duration',
        render: value => `${value} years`
      },
      {
        key: 'tuition_fee',
        header: 'Tuition Fee',
        render: value => (value ? `$${parseFloat(value).toLocaleString()}` : 'Not Set')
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

    const actions = program => `
      <div class="flex space-x-2">
        <button
          onclick="editProgram('${program.id}')"
          class="text-primary-600 hover:text-primary-900"
        >
          Edit
        </button>
        <button
          onclick="deleteProgram('${program.id}')"
          class="text-red-600 hover:text-red-900"
        >
          Delete
        </button>
      </div>
    `

    const fetchPrograms = async () => {
      loading.value = true
      try {
        console.log('Fetching programs...')
        const response = await api.get('/admissions/programs/')
        console.log('Programs response:', response)
        console.log('Response data:', response.data)
        console.log('Response status:', response.status)

        // Handle different response formats
        if (response.data.results) {
          programs.value = response.data.results
          console.log('Using results array:', programs.value)
        } else if (Array.isArray(response.data)) {
          programs.value = response.data
          console.log('Using direct array:', programs.value)
        } else {
          programs.value = []
          console.log('No valid data found, setting empty array')
        }

        console.log('Final programs data:', programs.value)
        console.log('Programs count:', programs.value.length)

        // Apply initial filters
        applyFilters()
      } catch (error) {
        console.error('Error fetching programs:', error)
        console.error('Error response:', error.response)
        programs.value = []

        // Show user-friendly error message
        if (error.response?.status === 401) {
          console.error('Authentication error - user may need to log in again')
        } else if (error.response?.status === 403) {
          console.error('Permission error - user may not have access to programs')
        } else {
          console.error('Network or server error')
        }
      } finally {
        loading.value = false
      }
    }

    const fetchUniversities = async () => {
      try {
        const response = await api.get('/universities/')
        const universities = response.data.results || response.data
        universityOptions.value = universities.map(uni => ({
          value: uni.id,
          label: uni.name
        }))
      } catch (error) {
        console.error('Error fetching universities:', error)
      }
    }

    // Filter functions
    const applyFilters = () => {
      let filtered = [...programs.value]

      // Search filter
      if (filters.search) {
        const searchTerm = filters.search.toLowerCase()
        filtered = filtered.filter(
          program =>
            program.name.toLowerCase().includes(searchTerm) ||
            program.code.toLowerCase().includes(searchTerm) ||
            program.university.toLowerCase().includes(searchTerm)
        )
      }

      // Degree type filter
      if (filters.degree_type) {
        filtered = filtered.filter(program => program.degree_type === filters.degree_type)
      }

      // Study mode filter
      if (filters.study_mode) {
        filtered = filtered.filter(program => program.study_mode === filters.study_mode)
      }

      // Status filter
      if (filters.is_active !== '') {
        const isActive = filters.is_active === 'true'
        filtered = filtered.filter(program => program.is_active === isActive)
      }

      filteredPrograms.value = filtered
    }

    const clearFilters = () => {
      filters.search = ''
      filters.degree_type = ''
      filters.study_mode = ''
      filters.is_active = ''
      applyFilters()
    }

    // Watch for filter changes
    watch(
      filters,
      () => {
        applyFilters()
      },
      { deep: true }
    )

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      // Basic validation
      if (!formData.name) {
        errors.name = 'Program name is required'
        submitting.value = false
        return
      }
      if (!formData.code) {
        errors.code = 'Program code is required'
        submitting.value = false
        return
      }
      if (!formData.university_id) {
        errors.university_id = 'University is required'
        submitting.value = false
        return
      }
      if (!formData.degree_type) {
        errors.degree_type = 'Degree type is required'
        submitting.value = false
        return
      }
      if (!formData.study_mode) {
        errors.study_mode = 'Study mode is required'
        submitting.value = false
        return
      }
      if (!formData.duration_years) {
        errors.duration_years = 'Duration is required'
        submitting.value = false
        return
      }
      if (!formData.description) {
        errors.description = 'Description is required'
        submitting.value = false
        return
      }
      if (!formData.requirements) {
        errors.requirements = 'Requirements are required'
        submitting.value = false
        return
      }

      try {
        const url = editingProgram.value
          ? `/admissions/programs/${editingProgram.value.id}/`
          : '/admissions/programs/'
        const method = editingProgram.value ? 'PUT' : 'POST'

        // Convert numeric fields to proper types
        const submitData = {
          ...formData,
          duration_years: parseInt(formData.duration_years),
          tuition_fee: formData.tuition_fee ? parseFloat(formData.tuition_fee) : null,
          application_fee: formData.application_fee ? parseFloat(formData.application_fee) : 0
        }

        console.log('Submitting program data:', submitData)
        console.log('URL:', url, 'Method:', method)

        const response = await api({
          method,
          url,
          data: submitData
        })

        console.log('Response:', response)
        if (response.status === 200 || response.status === 201) {
          successMessage.value = editingProgram.value
            ? 'Program updated successfully!'
            : 'Program created successfully!'
          closeModal()
          await fetchPrograms()
          // Clear success message after 3 seconds
          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
        }
      } catch (error) {
        console.error('Error submitting program:', error)
        if (error.response?.data) {
          console.error('Error response data:', error.response.data)
          Object.assign(errors, error.response.data)
        }
      } finally {
        submitting.value = false
      }
    }

    const closeModal = () => {
      showCreateModal.value = false
      editingProgram.value = null
      Object.keys(formData).forEach(key => {
        if (key === 'is_active') {
          formData[key] = true
        } else {
          formData[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editProgram = id => {
      const program = programs.value.find(p => p.id === id)
      if (program) {
        editingProgram.value = program
        Object.assign(formData, program)
        showCreateModal.value = true
      }
    }

    const deleteProgram = async id => {
      if (confirm('Are you sure you want to delete this program?')) {
        try {
          await api.delete(`/admissions/programs/${id}/`)
          fetchPrograms()
        } catch (error) {
          console.error('Error deleting program:', error)
        }
      }
    }

    // Make functions available globally for inline onclick handlers
    window.editProgram = editProgram
    window.deleteProgram = deleteProgram

    onMounted(() => {
      console.log('Programs component mounted')
      fetchPrograms()
      fetchUniversities()
    })

    return {
      programs,
      filteredPrograms,
      loading,
      showCreateModal,
      editingProgram,
      submitting,
      universityOptions,
      formData,
      errors,
      degreeTypeOptions,
      studyModeOptions,
      columns,
      actions,
      successMessage,
      filters,
      fetchPrograms,
      fetchUniversities,
      handleSubmit,
      closeModal,
      editProgram,
      deleteProgram,
      applyFilters,
      clearFilters
    }
  }
}
</script>
