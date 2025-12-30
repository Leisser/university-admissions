<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Program Requirements</h1>
        <p class="text-gray-600">Set admission criteria for program intakes</p>
      </div>
      <div class="flex items-center gap-2">
        <Button @click="fetchProgramRequirements" variant="outline">
          <ArrowPathIcon class="h-4 w-4 mr-1" />
          Refresh
        </Button>
        <Button @click="showCreateModal = true"> Add Requirement </Button>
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
            v-model="filters.requirement_type"
            label="Requirement Type"
            :options="requirementTypeOptions"
            placeholder="All Types"
          />
          <Select
            v-model="filters.priority_level"
            label="Priority Level"
            :options="priorityLevelOptions"
            placeholder="All Levels"
          />
          <div class="flex items-end gap-2">
            <Button @click="applyFilters" class="flex-1"> Apply Filters </Button>
            <Button @click="clearFilters" variant="outline" class="flex-1"> Clear Filters </Button>
          </div>
        </div>
      </div>
    </Card>

    <!-- Success Message -->
    <div
      v-if="successMessage"
      class="mb-4 p-4 bg-green-100 border border-green-400 text-green-700 rounded"
    >
      {{ successMessage }}
    </div>

    <!-- Program Requirements Table -->
    <Card>
      <div class="p-6 border-b border-gray-200">
        <div class="flex items-center justify-between">
          <div>
            <h3 class="text-lg font-medium text-gray-900">Program Requirements</h3>
            <p class="text-sm text-gray-500">
              {{ programRequirements.length }} requirement{{
                programRequirements.length !== 1 ? 's' : ''
              }}
              <span v-if="hasActiveFilters" class="text-blue-600"> (filtered) </span>
            </p>
          </div>
        </div>
      </div>
      <div v-if="loading" class="p-6 text-center">
        <div class="text-gray-500">Loading program requirements...</div>
      </div>
      <div v-else-if="programRequirements.length === 0" class="p-6 text-center">
        <div class="text-gray-500 mb-4">No program requirements found</div>
        <Button @click="showCreateModal = true" size="sm">
          <PlusIcon class="h-4 w-4 mr-1" />
          Create First Requirement
        </Button>
      </div>
      <DataTable
        v-else
        :columns="columns"
        :data="programRequirements"
        :loading="loading"
        :actions="actions"
      />
    </Card>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingRequirement"
      :title="editingRequirement ? 'Edit Program Requirement' : 'Add Program Requirement'"
      size="lg"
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

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.title"
            label="Requirement Title"
            placeholder="e.g., Academic Requirements"
            :error="errors.title"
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

        <Textarea
          v-model="formData.description"
          label="Description"
          placeholder="Detailed description of the requirement"
          :error="errors.description"
          required
        />

        <Select
          v-model="formData.priority_level"
          label="Priority Level"
          :options="priorityLevelOptions"
          placeholder="Select Priority"
          :error="errors.priority_level"
          required
        />

        <!-- Academic Requirements -->
        <div
          v-if="formData.requirement_type === 'academic'"
          class="space-y-4 p-4 bg-gray-50 rounded-lg"
        >
          <h4 class="font-medium text-gray-900">Academic Requirements</h4>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              v-model="formData.minimum_gpa"
              type="number"
              step="0.01"
              min="0"
              max="4"
              label="Minimum GPA"
              placeholder="3.0"
              :error="errors.minimum_gpa"
            />
            <Input
              v-model="formData.minimum_percentage"
              type="number"
              step="0.01"
              min="0"
              max="100"
              label="Minimum Percentage"
              placeholder="75.0"
              :error="errors.minimum_percentage"
            />
          </div>
        </div>

        <!-- Age Requirements -->
        <div v-if="formData.requirement_type === 'age'" class="space-y-4 p-4 bg-gray-50 rounded-lg">
          <h4 class="font-medium text-gray-900">Age Requirements</h4>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              v-model="formData.minimum_age"
              type="number"
              min="0"
              label="Minimum Age"
              placeholder="18"
              :error="errors.minimum_age"
            />
            <Input
              v-model="formData.maximum_age"
              type="number"
              min="0"
              label="Maximum Age"
              placeholder="35"
              :error="errors.maximum_age"
            />
          </div>
        </div>

        <!-- Document Requirements -->
        <div
          v-if="formData.requirement_type === 'document'"
          class="space-y-4 p-4 bg-gray-50 rounded-lg"
        >
          <h4 class="font-medium text-gray-900">Document Requirements</h4>
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">Required Documents</label>
            <div class="space-y-2">
              <div
                v-for="(doc, index) in formData.required_documents"
                :key="index"
                class="flex items-center space-x-2"
              >
                <Input
                  v-model="formData.required_documents[index]"
                  placeholder="Document type (e.g., transcript, certificate)"
                  class="flex-1"
                />
                <Button type="button" variant="secondary" size="sm" @click="removeDocument(index)">
                  Remove
                </Button>
              </div>
              <Button type="button" variant="secondary" size="sm" @click="addDocument">
                Add Document
              </Button>
            </div>
          </div>
          <Input
            v-model="formData.document_deadline"
            type="date"
            label="Document Deadline"
            :error="errors.document_deadline"
          />
        </div>

        <!-- Language Requirements -->
        <div
          v-if="formData.requirement_type === 'language'"
          class="space-y-4 p-4 bg-gray-50 rounded-lg"
        >
          <h4 class="font-medium text-gray-900">Language Requirements</h4>
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700"
              >Language Requirements (JSON)</label
            >
            <Textarea
              v-model="languageRequirementsText"
              placeholder='{"english": {"minimum_score": 6.5, "test_type": "IELTS"}}'
              rows="3"
              :error="errors.language_requirements"
            />
            <p class="text-xs text-gray-500">Enter language requirements in JSON format</p>
          </div>
        </div>

        <Textarea
          v-model="formData.notes"
          label="Notes"
          placeholder="Additional notes or instructions"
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
import { ref, reactive, onMounted, computed, watch } from 'vue'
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
  name: 'ProgramRequirements',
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
    const programRequirements = ref([])
    const loading = ref(true)
    const showCreateModal = ref(false)
    const editingRequirement = ref(null)
    const submitting = ref(false)
    const programIntakeOptions = ref([])
    const successMessage = ref('')

    const filters = reactive({
      program_intake_id: '',
      requirement_type: '',
      priority_level: ''
    })

    const formData = reactive({
      program_intake_id: '',
      title: '',
      description: '',
      requirement_type: '',
      priority_level: 'mandatory',
      minimum_age: '',
      maximum_age: '',
      minimum_gpa: '',
      minimum_percentage: '',
      required_documents: [],
      document_deadline: '',
      language_requirements: {},
      notes: '',
      is_active: true
    })

    const errors = reactive({})

    const requirementTypeOptions = [
      { value: 'academic', label: 'Academic Requirements' },
      { value: 'document', label: 'Document Requirements' },
      { value: 'age', label: 'Age Requirements' },
      { value: 'language', label: 'Language Requirements' },
      { value: 'medical', label: 'Medical Requirements' },
      { value: 'financial', label: 'Financial Requirements' },
      { value: 'other', label: 'Other Requirements' }
    ]

    const priorityLevelOptions = [
      { value: 'mandatory', label: 'Mandatory' },
      { value: 'recommended', label: 'Recommended' },
      { value: 'optional', label: 'Optional' }
    ]

    const languageRequirementsText = computed({
      get: () => {
        return JSON.stringify(formData.language_requirements, null, 2)
      },
      set: value => {
        try {
          formData.language_requirements = JSON.parse(value)
        } catch (e) {
          // Invalid JSON, keep the text as is
        }
      }
    })

    const hasActiveFilters = computed(() => {
      return filters.program_intake_id || filters.requirement_type || filters.priority_level
    })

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
        key: 'requirement_type',
        header: 'Type',
        render: value => value.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())
      },
      {
        key: 'priority_level',
        header: 'Priority',
        render: value => `
          <span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
            value === 'mandatory'
              ? 'bg-red-100 text-red-800'
              : value === 'recommended'
                ? 'bg-yellow-100 text-yellow-800'
                : 'bg-green-100 text-green-800'
          }">
            ${value.charAt(0).toUpperCase() + value.slice(1)}
          </span>
        `
      },
      {
        key: 'minimum_gpa',
        header: 'Min GPA',
        render: value => value || '-'
      },
      {
        key: 'minimum_percentage',
        header: 'Min %',
        render: value => (value ? `${value}%` : '-')
      },
      {
        key: 'minimum_age',
        header: 'Min Age',
        render: value => value || '-'
      },
      {
        key: 'maximum_age',
        header: 'Max Age',
        render: value => value || '-'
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

    const fetchProgramRequirements = async () => {
      loading.value = true
      try {
        console.log('Fetching program requirements...')
        const params = new URLSearchParams()
        if (filters.program_intake_id) params.append('program_intake', filters.program_intake_id)
        if (filters.requirement_type) params.append('requirement_type', filters.requirement_type)
        if (filters.priority_level) params.append('priority_level', filters.priority_level)

        const url = `/admissions/program-requirements/?${params}`
        console.log('API URL:', url)

        const response = await api.get(url)
        console.log('Program requirements response:', response.data)

        programRequirements.value = response.data.results || response.data
        console.log('Program requirements set to:', programRequirements.value)
        console.log('Number of requirements:', programRequirements.value.length)
      } catch (error) {
        console.error('Error fetching program requirements:', error)
        console.error('Error details:', error.response?.data)
        programRequirements.value = []
      } finally {
        loading.value = false
      }
    }

    const fetchProgramIntakes = async () => {
      try {
        console.log('Fetching program intakes for requirements...')
        const response = await api.get('/admissions/program-intakes/')
        const programIntakes = response.data.results || response.data
        console.log('Program intakes response:', programIntakes)

        if (programIntakes.length > 0) {
          console.log('First program intake structure:', programIntakes[0])
          console.log('Available keys:', Object.keys(programIntakes[0]))
        }

        programIntakeOptions.value = programIntakes.map(pi => {
          // Clean up program and intake names by removing university extensions
          const programName = pi.program
            ? pi.program.replace(/\s*\([^)]*\)$/, '').trim()
            : 'Unknown Program'
          const intakeName = pi.intake
            ? pi.intake.replace(/\s*\([^)]*\)$/, '').trim()
            : 'Unknown Intake'
          return {
            value: pi.id,
            label: `${programName} - ${intakeName}`
          }
        })

        console.log('Program intake options:', programIntakeOptions.value)
      } catch (error) {
        console.error('Error fetching program intakes:', error)
      }
    }

    const applyFilters = () => {
      fetchProgramRequirements()
    }

    const clearFilters = () => {
      filters.program_intake_id = ''
      filters.requirement_type = ''
      filters.priority_level = ''
      fetchProgramRequirements()
    }

    const addDocument = () => {
      formData.required_documents.push('')
    }

    const removeDocument = index => {
      formData.required_documents.splice(index, 1)
    }

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        // Basic validation
        if (
          !formData.program_intake_id ||
          formData.program_intake_id === '' ||
          formData.program_intake_id === null ||
          formData.program_intake_id === undefined
        ) {
          errors.program_intake_id = 'Program intake is required'
          submitting.value = false
          return
        }

        // Validate UUID format for program_intake_id
        const uuidRegex =
          /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i
        if (!uuidRegex.test(formData.program_intake_id)) {
          errors.program_intake_id = 'Invalid program intake selection'
          submitting.value = false
          return
        }
        if (!formData.title) {
          errors.title = 'Title is required'
          submitting.value = false
          return
        }
        if (!formData.description) {
          errors.description = 'Description is required'
          submitting.value = false
          return
        }
        if (!formData.requirement_type) {
          errors.requirement_type = 'Requirement type is required'
          submitting.value = false
          return
        }

        // Prepare data for submission
        const submitData = { ...formData }

        // Ensure program_intake_id is included and valid
        if (!submitData.program_intake_id) {
          console.error('program_intake_id is missing from submitData!')
          errors.program_intake_id = 'Program intake is required'
          submitting.value = false
          return
        }

        // Set both program_intake and program_intake_id to the same value
        // The API expects both fields with the same UUID
        submitData.program_intake = submitData.program_intake_id

        // Clean up empty values and convert to proper types
        if (!submitData.minimum_age || submitData.minimum_age === '') {
          delete submitData.minimum_age
        } else {
          submitData.minimum_age = parseInt(submitData.minimum_age)
        }

        if (!submitData.maximum_age || submitData.maximum_age === '') {
          delete submitData.maximum_age
        } else {
          submitData.maximum_age = parseInt(submitData.maximum_age)
        }

        if (!submitData.minimum_gpa || submitData.minimum_gpa === '') {
          delete submitData.minimum_gpa
        } else {
          submitData.minimum_gpa = parseFloat(submitData.minimum_gpa)
        }

        if (!submitData.minimum_percentage || submitData.minimum_percentage === '') {
          delete submitData.minimum_percentage
        } else {
          submitData.minimum_percentage = parseFloat(submitData.minimum_percentage)
        }

        if (!submitData.document_deadline || submitData.document_deadline === '') {
          delete submitData.document_deadline
        }

        // Filter out empty documents and ensure it's an array
        submitData.required_documents = submitData.required_documents.filter(
          doc => doc && doc.trim()
        )

        // Ensure language_requirements is an object
        if (
          !submitData.language_requirements ||
          typeof submitData.language_requirements !== 'object'
        ) {
          submitData.language_requirements = {}
        }

        const url = editingRequirement.value
          ? `/admissions/program-requirements/${editingRequirement.value.id}/`
          : '/admissions/program-requirements/'
        const method = editingRequirement.value ? 'PUT' : 'POST'

        console.log('Submitting program requirement data:', submitData)
        console.log('Program intake ID value:', submitData.program_intake_id)
        console.log('Program intake value:', submitData.program_intake)
        console.log(
          'Both fields match?',
          submitData.program_intake_id === submitData.program_intake
        )
        console.log('Program intake ID type:', typeof submitData.program_intake_id)
        console.log('Program intake type:', typeof submitData.program_intake)
        console.log('Is program_intake_id empty?', !submitData.program_intake_id)
        console.log('Is program_intake empty?', !submitData.program_intake)
        console.log(
          'Program intake ID string representation:',
          String(submitData.program_intake_id)
        )
        console.log('Program intake string representation:', String(submitData.program_intake))

        const response = await api({
          method,
          url,
          data: submitData
        })

        console.log('Program requirement response:', response)
        if (response.status === 200 || response.status === 201) {
          // Show success message
          successMessage.value = editingRequirement.value
            ? 'Program requirement updated successfully!'
            : 'Program requirement created successfully!'

          // Clear success message after 3 seconds
          setTimeout(() => {
            successMessage.value = ''
          }, 3000)

          closeModal()
          fetchProgramRequirements()
        }
      } catch (error) {
        console.error('Error submitting program requirement:', error)
        console.error('Error response:', error.response)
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
      editingRequirement.value = null
      Object.keys(formData).forEach(key => {
        if (key === 'is_active') {
          formData[key] = true
        } else if (key === 'priority_level') {
          formData[key] = 'mandatory'
        } else if (key === 'required_documents') {
          formData[key] = []
        } else if (key === 'language_requirements') {
          formData[key] = {}
        } else {
          formData[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editRequirement = id => {
      const requirement = programRequirements.value.find(r => r.id === id)
      if (requirement) {
        editingRequirement.value = requirement
        formData.program_intake_id = requirement.program_intake_id || requirement.program_intake?.id
        formData.title = requirement.title || ''
        formData.description = requirement.description || ''
        formData.requirement_type = requirement.requirement_type || ''
        formData.priority_level = requirement.priority_level || 'mandatory'
        formData.minimum_age = requirement.minimum_age || ''
        formData.maximum_age = requirement.maximum_age || ''
        formData.minimum_gpa = requirement.minimum_gpa || ''
        formData.minimum_percentage = requirement.minimum_percentage || ''
        formData.required_documents = requirement.required_documents || []
        formData.document_deadline = requirement.document_deadline || ''
        formData.language_requirements = requirement.language_requirements || {}
        formData.notes = requirement.notes || ''
        formData.is_active = requirement.is_active !== false
        showCreateModal.value = true
      }
    }

    const deleteRequirement = async id => {
      if (confirm('Are you sure you want to delete this requirement?')) {
        try {
          await api.delete(`/admissions/program-requirements/${id}/`)
          fetchProgramRequirements()
        } catch (error) {
          console.error('Error deleting requirement:', error)
        }
      }
    }

    // Make functions available globally for inline onclick handlers
    window.editRequirement = editRequirement
    window.deleteRequirement = deleteRequirement

    // Watch for filter changes and apply automatically
    watch(
      filters,
      () => {
        fetchProgramRequirements()
      },
      { deep: true }
    )

    onMounted(() => {
      console.log('Program Requirements component mounted!')
      fetchProgramRequirements()
      fetchProgramIntakes()
    })

    return {
      programRequirements,
      loading,
      showCreateModal,
      editingRequirement,
      submitting,
      successMessage,
      programIntakeOptions,
      filters,
      formData,
      errors,
      requirementTypeOptions,
      priorityLevelOptions,
      languageRequirementsText,
      hasActiveFilters,
      columns,
      actions,
      applyFilters,
      clearFilters,
      addDocument,
      removeDocument,
      handleSubmit,
      closeModal
    }
  }
}
</script>
