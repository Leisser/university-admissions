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
        <h1 class="text-2xl font-bold text-gray-900">Faculties</h1>
        <p class="text-gray-600">Manage academic faculties (schools/colleges)</p>
      </div>
      <div class="flex space-x-3">
        <ButtonComponent variant="secondary" @click="loadFaculties" :loading="loading"> Refresh </ButtonComponent>
        <ButtonComponent @click="showCreateModal = true"> Create Faculty </ButtonComponent>
      </div>
    </div>

    <!-- Faculties Table -->
    <Card>
      <DataTable :columns="columns" :data="faculties" :loading="loading" :actions="actions" />
    </Card>

    <!-- View Details Modal -->
    <Modal :is-open="!!viewingFaculty" title="Faculty Details" size="lg" @close="viewingFaculty = null">
      <div v-if="viewingFaculty" class="space-y-6">
        <!-- Basic Information -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Basic Information</h3>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-sm font-medium text-gray-500">Faculty Code</label>
              <p class="text-gray-900 font-mono">{{ viewingFaculty.code }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Faculty Name</label>
              <p class="text-gray-900">{{ viewingFaculty.name }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">University</label>
              <p class="text-gray-900">{{ viewingFaculty.university?.name || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Dean</label>
              <p class="text-gray-900">{{ viewingFaculty.dean_name || 'Not assigned' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Status</label>
              <span :class="viewingFaculty.is_active ? 'text-green-600' : 'text-gray-400'">
                {{ viewingFaculty.is_active ? 'Active' : 'Inactive' }}
              </span>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Established Date</label>
              <p class="text-gray-900">{{ viewingFaculty.established_date ? new Date(viewingFaculty.established_date).toLocaleDateString() : 'N/A' }}</p>
            </div>
          </div>
        </div>

        <!-- Contact Information -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Contact Information</h3>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-sm font-medium text-gray-500">Email</label>
              <p class="text-gray-900">{{ viewingFaculty.email || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Phone</label>
              <p class="text-gray-900">{{ viewingFaculty.phone || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Website</label>
              <p class="text-gray-900">
                <a v-if="viewingFaculty.website" :href="viewingFaculty.website" target="_blank" class="text-blue-600 hover:underline">
                  {{ viewingFaculty.website }}
                </a>
                <span v-else>N/A</span>
              </p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Office</label>
              <p class="text-gray-900">{{ viewingFaculty.building || '' }} {{ viewingFaculty.office_number || '' }}</p>
            </div>
          </div>
        </div>

        <!-- Description -->
        <div v-if="viewingFaculty.description">
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Description</h3>
          <p class="text-gray-700">{{ viewingFaculty.description }}</p>
        </div>

        <!-- Statistics -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Statistics</h3>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-sm font-medium text-gray-500">Number of Schools</label>
              <p class="text-gray-900 text-2xl font-bold">{{ viewingFaculty.school_count || 0 }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Number of Departments</label>
              <p class="text-gray-900 text-2xl font-bold">{{ viewingFaculty.department_count || 0 }}</p>
            </div>
          </div>
        </div>
      </div>
    </Modal>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingFaculty"
      :title="editingFaculty ? 'Edit Faculty' : 'Create Faculty'"
      size="lg"
      @close="closeModal"
    >
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <Input
          v-model="formData.name"
          label="Faculty Name"
          placeholder="e.g., Faculty of Engineering"
          :error="errors.name"
          required
        />

        <div class="grid grid-cols-2 gap-4">
          <Input
            v-model="formData.code"
            label="Faculty Code"
            placeholder="e.g., ENG"
            :error="errors.code"
            required
          />
          <Input
            v-model="formData.established_date"
            label="Established Date"
            type="date"
            :error="errors.established_date"
          />
        </div>

        <div class="grid grid-cols-2 gap-4">
          <Input
            v-model="formData.email"
            label="Email"
            type="email"
            placeholder="faculty@university.edu"
            :error="errors.email"
          />
          <Input
            v-model="formData.phone"
            label="Phone"
            placeholder="+256 XXX XXX XXX"
            :error="errors.phone"
          />
        </div>

        <Input
          v-model="formData.website"
          label="Website"
          type="url"
          placeholder="https://faculty.university.edu"
          :error="errors.website"
        />

        <div class="grid grid-cols-2 gap-4">
          <Input
            v-model="formData.building"
            label="Building"
            placeholder="Main Building"
            :error="errors.building"
          />
          <Input
            v-model="formData.office_number"
            label="Office Number"
            placeholder="101"
            :error="errors.office_number"
          />
        </div>

        <Select
          v-model="formData.dean_id"
          label="Dean (Optional)"
          :options="deanOptions"
          :error="errors.dean"
        />

        <Textarea
          v-model="formData.description"
          label="Description"
          placeholder="Enter faculty description..."
          :error="errors.description"
          rows="3"
        />

        <div class="flex items-center">
          <input
            v-model="formData.is_active"
            type="checkbox"
            id="is_active"
            class="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
          />
          <label for="is_active" class="ml-2 block text-sm text-gray-900">Active</label>
        </div>

        <div class="flex justify-end space-x-3 pt-4 border-t">
          <ButtonComponent type="button" variant="outline" @click="closeModal">Cancel</ButtonComponent>
          <ButtonComponent type="submit" :loading="submitting">
            {{ editingFaculty ? 'Update Faculty' : 'Create Faculty' }}
          </ButtonComponent>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import api from '@/services/api'
import Card from '@/components/ui/Card.vue'
import ButtonComponent from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Textarea from '@/components/ui/Textarea.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'

export default {
  name: 'FacultyOrganizational',
  components: {
    Card,
    ButtonComponent,
    Input,
    Select,
    Textarea,
    Modal,
    DataTable
  },
  setup() {
    const loading = ref(false)
    const submitting = ref(false)
    const faculties = ref([])
    const facultyMembers = ref([])
    const showCreateModal = ref(false)
    const editingFaculty = ref(null)
    const viewingFaculty = ref(null)
    const successMessage = ref('')
    const errors = reactive({})

    const formData = reactive({
      name: '',
      code: '',
      description: '',
      email: '',
      phone: '',
      website: '',
      building: '',
      office_number: '',
      dean_id: '',
      is_active: true,
      established_date: ''
    })

    const deanOptions = computed(() => {
      const options = [{ value: '', label: 'None' }]
      facultyMembers.value.forEach(faculty => {
        if (faculty.status === 'active') {
          options.push({
            value: faculty.id,
            label: `${faculty.first_name} ${faculty.last_name} (${faculty.faculty_id || ''})`
          })
        }
      })
      return options
    })

    const columns = [
      {
        key: 'code',
        header: 'Code',
        render: (value) => `<span class="font-mono font-semibold text-gray-900">${value}</span>`
      },
      {
        key: 'name',
        header: 'Faculty Name',
        render: (value) => `<span class="font-medium text-gray-900">${value}</span>`
      },
      {
        key: 'dean_name',
        header: 'Dean',
        render: (value) => value || '<span class="text-gray-400">Not assigned</span>'
      },
      {
        key: 'school_count',
        header: 'Schools',
        render: (value) => value || 0
      },
      {
        key: 'department_count',
        header: 'Departments',
        render: (value) => value || 0
      },
      {
        key: 'is_active',
        header: 'Status',
        render: (value) => {
          const color = value ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
          return `<span class="px-2 py-1 text-xs font-semibold rounded-full ${color}">${value ? 'Active' : 'Inactive'}</span>`
        }
      }
    ]

    const actions = (faculty) => {
      return `
        <div class="flex space-x-2">
          <button onclick="window.viewFaculty('${faculty.id}')" class="text-blue-600 hover:text-blue-900 font-medium">View</button>
          <button onclick="window.editFaculty('${faculty.id}')" class="text-indigo-600 hover:text-indigo-900 font-medium">Edit</button>
          <button onclick="window.deleteFaculty('${faculty.id}')" class="text-red-600 hover:text-red-900 font-medium">Delete</button>
        </div>
      `
    }

    const loadFaculties = async () => {
      loading.value = true
      try {
        const response = await api.get('/academics/v1/faculties-organizational/', {
          params: {
            page_size: 1000
          }
        })
        const facultiesData = response.data.results || response.data || []
        
        // Enhance with additional data
        faculties.value = facultiesData.map((faculty) => {
          return {
            ...faculty,
            department_count: faculty.department_count || 0,
            school_count: faculty.school_count || 0,
            dean_name: faculty.dean 
              ? (typeof faculty.dean === 'object' 
                  ? `${faculty.dean.first_name || ''} ${faculty.dean.last_name || ''}`.trim()
                  : faculty.dean)
              : null
          }
        })
      } catch (error) {
        console.error('Error loading faculties:', error)
        faculties.value = []
      } finally {
        loading.value = false
      }
    }

    const loadFacultyMembers = async () => {
      try {
        const response = await api.get('/academics/v1/faculty/', {
          params: {
            page_size: 1000,
            status: 'active'
          }
        })
        facultyMembers.value = response.data.results || response.data || []
      } catch (error) {
        console.error('Error loading faculty members:', error)
        facultyMembers.value = []
      }
    }

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        const facultyData = {
          name: formData.name,
          code: formData.code,
          description: formData.description || '',
          email: formData.email || '',
          phone: formData.phone || '',
          website: formData.website || '',
          building: formData.building || '',
          office_number: formData.office_number || '',
          dean: formData.dean_id || null,
          is_active: formData.is_active,
          established_date: formData.established_date || null
        }

        if (editingFaculty.value) {
          await api.patch(`/academics/v1/faculties-organizational/${editingFaculty.value.id}/`, facultyData)
          successMessage.value = 'Faculty updated successfully!'
        } else {
          await api.post('/academics/v1/faculties-organizational/', facultyData)
          successMessage.value = 'Faculty created successfully!'
        }

        setTimeout(() => {
          successMessage.value = ''
        }, 5000)

        closeModal()
        loadFaculties()
      } catch (error) {
        console.error('Error creating/updating faculty:', error)
        if (error.response?.data) {
          Object.assign(errors, error.response.data)
        }
      } finally {
        submitting.value = false
      }
    }

    const closeModal = () => {
      showCreateModal.value = false
      editingFaculty.value = null
      Object.keys(formData).forEach(key => {
        formData[key] = key === 'is_active' ? true : ''
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    window.viewFaculty = (id) => {
      const faculty = faculties.value.find(f => f.id === id)
      if (faculty) {
        viewingFaculty.value = faculty
      }
    }

    window.editFaculty = async (id) => {
      const faculty = faculties.value.find(f => f.id === id)
      if (faculty) {
        try {
          const response = await api.get(`/academics/v1/faculties-organizational/${id}/`)
          const fullFaculty = response.data
          editingFaculty.value = fullFaculty

          formData.name = fullFaculty.name || ''
          formData.code = fullFaculty.code || ''
          formData.description = fullFaculty.description || ''
          formData.email = fullFaculty.email || ''
          formData.phone = fullFaculty.phone || ''
          formData.website = fullFaculty.website || ''
          formData.building = fullFaculty.building || ''
          formData.office_number = fullFaculty.office_number || ''
          formData.dean_id = fullFaculty.dean?.id || ''
          formData.is_active = fullFaculty.is_active !== undefined ? fullFaculty.is_active : true
          formData.established_date = fullFaculty.established_date || ''
        } catch (error) {
          console.error('Error loading faculty details:', error)
          editingFaculty.value = faculty
        }
      }
    }

    window.deleteFaculty = async (id) => {
      const faculty = faculties.value.find(f => f.id === id)
      if (faculty && confirm(`Are you sure you want to delete ${faculty.name}? This action cannot be undone.`)) {
        try {
          await api.delete(`/academics/v1/faculties-organizational/${id}/`)
          successMessage.value = 'Faculty deleted successfully!'
          setTimeout(() => {
            successMessage.value = ''
          }, 5000)
          loadFaculties()
        } catch (error) {
          console.error('Error deleting faculty:', error)
          alert('Error deleting faculty. Please try again.')
        }
      }
    }

    onMounted(() => {
      loadFaculties()
      loadFacultyMembers()
    })

    return {
      loading,
      submitting,
      faculties,
      showCreateModal,
      editingFaculty,
      viewingFaculty,
      formData,
      errors,
      successMessage,
      columns,
      actions,
      deanOptions,
      handleSubmit,
      closeModal,
      loadFaculties
    }
  }
}
</script>

