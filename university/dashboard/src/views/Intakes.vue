<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Intake Management</h1>
        <p class="text-gray-600">Manage university intakes and admission periods</p>
      </div>
      <Button @click="showCreateModal = true"> Create Intake </Button>
    </div>

    <!-- Intakes Table -->
    <Card>
      <DataTable :columns="columns" :data="intakes" :loading="loading" :actions="actions" />
    </Card>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingIntake"
      :title="editingIntake ? 'Edit Intake' : 'Create Intake'"
      size="lg"
      @close="closeModal"
    >
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <!-- Intake Name -->
        <Input
          v-model="formData.name"
          label="Intake Name"
          placeholder="e.g., Fall 2025 Intake, January 2026 Admission"
          :error="errors.name"
          required
        />

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Select
            v-model="formData.university"
            label="University Branch"
            :options="universityOptions"
            placeholder="Select University Branch"
            :error="errors.university"
            required
          />

          <SeasonSelect
            v-model="formData.season_name"
            label="Season"
            placeholder="Select Season"
            :error="errors.season_name"
            :university-id="formData.university"
            required
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.start_date"
            type="date"
            label="Intake Start Date"
            :error="errors.start_date"
            required
          />

          <Input
            v-model="formData.end_date"
            type="date"
            label="Intake End Date"
            :error="errors.end_date"
            required
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.application_start_date"
            type="date"
            label="Application Start Date"
            :error="errors.application_start_date"
            required
          />

          <Input
            v-model="formData.application_end_date"
            type="date"
            label="Application End Date"
            :error="errors.application_end_date"
            required
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.registration_start_date"
            type="date"
            label="Registration Start Date"
            :error="errors.registration_start_date"
          />

          <Input
            v-model="formData.registration_end_date"
            type="date"
            label="Registration End Date"
            :error="errors.registration_end_date"
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.classes_start_date"
            type="date"
            label="Classes Start Date"
            :error="errors.classes_start_date"
          />

          <Input
            v-model="formData.classes_end_date"
            type="date"
            label="Classes End Date"
            :error="errors.classes_end_date"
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

          <Select
            v-model="formData.status"
            label="Status"
            :options="[
              { value: 'planning', label: 'Planning' },
              { value: 'open', label: 'Open for Applications' },
              { value: 'closed', label: 'Applications Closed' },
              { value: 'in_progress', label: 'In Progress' },
              { value: 'completed', label: 'Completed' },
              { value: 'cancelled', label: 'Cancelled' }
            ]"
            placeholder="Select Status"
            :error="errors.status"
            required
          />
        </div>

        <Textarea
          v-model="formData.description"
          label="Description"
          placeholder="Enter intake description"
          :error="errors.description"
        />

        <Textarea
          v-model="formData.notes"
          label="Notes"
          placeholder="Enter any additional notes"
          :error="errors.notes"
        />

        <div class="flex items-center">
          <input
            v-model="formData.is_active"
            type="checkbox"
            id="is_active"
            class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label for="is_active" class="ml-2 block text-sm text-gray-900"> Active Intake </label>
        </div>

        <!-- General Errors -->
        <div
          v-if="errors.non_field_errors || errors.general"
          class="p-3 bg-red-50 border border-red-200 rounded-lg"
        >
          <div v-if="errors.non_field_errors" class="text-red-600 text-sm">
            <ul class="list-disc list-inside">
              <li v-for="error in errors.non_field_errors" :key="error">{{ error }}</li>
            </ul>
          </div>
          <div v-if="errors.general" class="text-red-600 text-sm">
            {{ errors.general }}
          </div>
        </div>

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeModal"> Cancel </Button>
          <Button type="submit" :loading="submitting">
            {{ editingIntake ? 'Update' : 'Create' }} Intake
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
import SeasonSelect from '@/components/ui/SeasonSelect.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import api from '@/services/api'

export default {
  name: 'Intakes',
  components: {
    Card,
    Button,
    Input,
    Textarea,
    Select,
    SeasonSelect,
    Modal,
    DataTable
  },
  setup() {
    const intakes = ref([])
    const loading = ref(true)
    const showCreateModal = ref(false)
    const editingIntake = ref(null)
    const submitting = ref(false)
    const universityOptions = ref([])

    const formData = reactive({
      name: '', // Custom name for the intake
      university: '', // Changed from university_id to university (foreign key)
      season_name: '', // Changed from season_id to season_name (foreign key)
      start_date: '',
      end_date: '',
      application_start_date: '',
      application_end_date: '',
      registration_start_date: '',
      registration_end_date: '',
      classes_start_date: '',
      classes_end_date: '',
      max_capacity: 100,
      status: 'planning',
      description: '',
      notes: '',
      is_active: true
    })

    const errors = reactive({})

    const columns = [
      {
        key: 'name',
        header: 'Intake Name'
      },
      {
        key: 'season_name_display',
        header: 'Season'
      },
      {
        key: 'university_name',
        header: 'University'
      },
      {
        key: 'year',
        header: 'Year'
      },
      {
        key: 'application_start_date',
        header: 'App Start',
        render: value => new Date(value).toLocaleDateString()
      },
      {
        key: 'application_end_date',
        header: 'App End',
        render: value => new Date(value).toLocaleDateString()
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

    const actions = intake => `
      <div class="flex space-x-2">
        <button
          onclick="editIntake('${intake.id}')"
          class="text-primary-600 hover:text-primary-900"
        >
          Edit
        </button>
        <button
          onclick="deleteIntake('${intake.id}')"
          class="text-red-600 hover:text-red-900"
        >
          Delete
        </button>
      </div>
    `

    const fetchIntakes = async () => {
      loading.value = true
      try {
        const response = await api.get('/admissions/intakes/')
        intakes.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching intakes:', error)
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

    // Watch for university changes to reset season selection
    watch(
      () => formData.university,
      newUniversity => {
        if (newUniversity) {
          formData.season_name = '' // Reset season selection
        }
      }
    )

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        const url = editingIntake.value
          ? `/admissions/intakes/${editingIntake.value.id}/`
          : '/admissions/intakes/'
        const method = editingIntake.value ? 'PUT' : 'POST'

        console.log('Creating/Updating intake - URL:', url, 'Method:', method, 'Data:', formData)
        console.log('Form data details:', {
          name: formData.name,
          university: formData.university,
          season_name: formData.season_name,
          season_name_type: typeof formData.season_name,
          season_name_is_array: Array.isArray(formData.season_name)
        })

        const response = await api({
          method,
          url,
          data: formData
        })

        console.log('Intake API response:', response.status, response.data)

        if (response.status === 200 || response.status === 201) {
          closeModal()
          fetchIntakes()
        }
      } catch (error) {
        console.error('Error creating/updating intake:', error)
        console.error('Error response:', error.response)
        if (error.response?.data) {
          Object.assign(errors, error.response.data)
        } else {
          errors.general = 'Failed to save intake. Please try again.'
        }
      } finally {
        submitting.value = false
      }
    }

    const closeModal = () => {
      showCreateModal.value = false
      editingIntake.value = null
      Object.keys(formData).forEach(key => {
        if (key === 'is_active') {
          formData[key] = true
        } else if (key === 'year') {
          formData[key] = new Date().getFullYear()
        } else {
          formData[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editIntake = id => {
      const intake = intakes.value.find(i => i.id === id)
      if (intake) {
        editingIntake.value = intake
        // Map the intake data to form data structure
        formData.name = intake.name || ''
        formData.university = intake.university?.id || intake.university
        formData.season_name = intake.season_name?.id || intake.season_name
        formData.start_date = intake.start_date
        formData.end_date = intake.end_date
        formData.application_start_date = intake.application_start_date
        formData.application_end_date = intake.application_end_date
        formData.registration_start_date = intake.registration_start_date || ''
        formData.registration_end_date = intake.registration_end_date || ''
        formData.classes_start_date = intake.classes_start_date || ''
        formData.classes_end_date = intake.classes_end_date || ''
        formData.max_capacity = intake.max_capacity || 100
        formData.status = intake.status || 'planning'
        formData.description = intake.description || ''
        formData.notes = intake.notes || ''
        formData.is_active = intake.is_active !== false

        showCreateModal.value = true
        // Fetch seasons for the selected university
        if (intake.university) {
          fetchSeasons(intake.university)
        }
      }
    }

    const deleteIntake = async id => {
      if (confirm('Are you sure you want to delete this intake?')) {
        try {
          console.log('Deleting intake with ID:', id)
          await api.delete(`/admissions/intakes/${id}/`)
          console.log('Intake deleted successfully')
          fetchIntakes()
        } catch (error) {
          console.error('Error deleting intake:', error)
          console.error('Error response:', error.response)
        }
      }
    }

    // Make functions available globally for inline onclick handlers
    window.editIntake = editIntake
    window.deleteIntake = deleteIntake

    onMounted(() => {
      fetchIntakes()
      fetchUniversities()
    })

    return {
      intakes,
      loading,
      showCreateModal,
      editingIntake,
      submitting,
      universityOptions,
      formData,
      errors,
      columns,
      actions,
      handleSubmit,
      closeModal
    }
  }
}
</script>
