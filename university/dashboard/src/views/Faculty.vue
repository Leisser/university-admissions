<template>
  <div class="space-y-6">
    <!-- Success Message -->
    <div v-if="successMessage" class="bg-green-50 border border-green-200 rounded-md p-4">
      <div class="flex">
        <div class="flex-shrink-0">
          <svg class="h-5 w-5 text-green-400" viewBox="0 0 20 20" fill="currentColor">
            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
          </svg>
        </div>
        <div class="ml-3">
          <p class="text-sm font-medium text-green-800">{{ successMessage }}</p>
        </div>
      </div>
    </div>

    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Faculty Members</h1>
        <p class="text-gray-600">Create faculty and map them to schools/departments</p>
      </div>
      <div class="flex space-x-3">
        <ButtonComponent variant="secondary" @click="loadFaculty" :loading="loading">Refresh</ButtonComponent>
        <ButtonComponent @click="showCreateModal = true">Add Faculty Member</ButtonComponent>
      </div>
    </div>

    <!-- Faculty Table -->
    <Card>
      <DataTable :columns="columns" :data="faculty" :loading="loading" :actions="actions" />
    </Card>

    <!-- View Details Modal -->
    <Modal :is-open="!!viewingFaculty" title="Faculty Member Details" size="lg" @close="viewingFaculty = null">
      <div v-if="viewingFaculty" class="space-y-6">
        <!-- Personal Information -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Personal Information</h3>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-sm font-medium text-gray-500">Faculty ID</label>
              <p class="text-gray-900 font-mono">{{ viewingFaculty.faculty_id }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Full Name</label>
              <p class="text-gray-900">{{ viewingFaculty.first_name }} {{ viewingFaculty.middle_name }} {{ viewingFaculty.last_name }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Email</label>
              <p class="text-gray-900">{{ viewingFaculty.email || viewingFaculty.user?.email || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Phone</label>
              <p class="text-gray-900">{{ viewingFaculty.phone || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Office Phone</label>
              <p class="text-gray-900">{{ viewingFaculty.office_phone || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Office</label>
              <p class="text-gray-900">{{ viewingFaculty.building || '' }} {{ viewingFaculty.office_number || '' }}</p>
            </div>
          </div>
        </div>

        <!-- Academic Information -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Academic Information</h3>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-sm font-medium text-gray-500">Current Rank</label>
              <p class="text-gray-900">{{ viewingFaculty.current_rank?.name || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Highest Degree</label>
              <p class="text-gray-900">{{ viewingFaculty.highest_degree || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Degree Field</label>
              <p class="text-gray-900">{{ viewingFaculty.degree_field || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Degree Year</label>
              <p class="text-gray-900">{{ viewingFaculty.degree_year || 'N/A' }}</p>
            </div>
          </div>
        </div>

        <!-- Employment Information -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Employment Information</h3>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-sm font-medium text-gray-500">Employment Type</label>
              <p class="text-gray-900">{{ viewingFaculty.employment_type || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Hire Date</label>
              <p class="text-gray-900">{{ viewingFaculty.hire_date ? new Date(viewingFaculty.hire_date).toLocaleDateString() : 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Tenured</label>
              <p class="text-gray-900">{{ viewingFaculty.is_tenured ? 'Yes' : 'No' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Status</label>
              <span :class="{
                'px-2 py-1 text-xs font-semibold rounded-full': true,
                'bg-green-100 text-green-800': viewingFaculty.status === 'active',
                'bg-yellow-100 text-yellow-800': viewingFaculty.status === 'on_leave',
                'bg-blue-100 text-blue-800': viewingFaculty.status === 'sabbatical',
                'bg-gray-100 text-gray-800': viewingFaculty.status === 'retired',
                'bg-red-100 text-red-800': viewingFaculty.status === 'inactive'
              }">
                {{ viewingFaculty.status || 'N/A' }}
              </span>
            </div>
          </div>
        </div>

        <!-- Department Appointments -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Department Appointments</h3>
          <div v-if="viewingFaculty.appointments && viewingFaculty.appointments.length > 0" class="space-y-3">
            <div v-for="apt in viewingFaculty.appointments" :key="apt.id" class="border rounded-lg p-4 bg-gray-50">
              <div class="grid grid-cols-2 gap-4">
                <div>
                  <label class="text-sm font-medium text-gray-500">School</label>
                  <p class="text-gray-900">{{ apt.school_name || apt.department?.school?.name || 'N/A' }}</p>
                </div>
                <div>
                  <label class="text-sm font-medium text-gray-500">Department</label>
                  <p class="text-gray-900">{{ apt.department_name || apt.department?.name || 'N/A' }} ({{ apt.department_code || apt.department?.code || '' }})</p>
                </div>
                <div>
                  <label class="text-sm font-medium text-gray-500">Appointment Type</label>
                  <p class="text-gray-900">{{ apt.appointment_type || 'N/A' }}</p>
                </div>
                <div>
                  <label class="text-sm font-medium text-gray-500">Percentage</label>
                  <p class="text-gray-900">{{ apt.percentage || 100 }}%</p>
                </div>
                <div>
                  <label class="text-sm font-medium text-gray-500">Start Date</label>
                  <p class="text-gray-900">{{ apt.start_date ? new Date(apt.start_date).toLocaleDateString() : 'N/A' }}</p>
                </div>
                <div>
                  <label class="text-sm font-medium text-gray-500">Status</label>
                  <span :class="apt.is_active ? 'text-green-600' : 'text-gray-400'">
                    {{ apt.is_active ? 'Active' : 'Inactive' }}
                  </span>
                </div>
              </div>
            </div>
          </div>
          <p v-else class="text-gray-500">No department appointments</p>
        </div>

        <!-- Research Interests -->
        <div v-if="viewingFaculty.research_interests">
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Research Interests</h3>
          <p class="text-gray-700">{{ viewingFaculty.research_interests }}</p>
        </div>
      </div>
    </Modal>

    <!-- Create/Edit Faculty Modal -->
    <Modal
      :is-open="showCreateModal || !!editingFaculty"
      :title="editingFaculty ? 'Edit Faculty Member' : 'Create Faculty Member'"
      size="lg"
      @close="closeModal"
    >
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <div class="grid grid-cols-2 gap-4">
          <Input
            v-model="formData.first_name"
            label="First Name"
            placeholder="John"
            :error="errors.first_name"
            required
          />
          <Input
            v-model="formData.last_name"
            label="Last Name"
            placeholder="Doe"
            :error="errors.last_name"
            required
          />
        </div>

        <div class="grid grid-cols-2 gap-4">
          <Input
            v-model="formData.middle_name"
            label="Middle Name"
            placeholder="Middle"
            :error="errors.middle_name"
          />
          <Input
            v-model="formData.preferred_name"
            label="Preferred Name"
            placeholder="Preferred"
            :error="errors.preferred_name"
          />
        </div>

        <div class="grid grid-cols-2 gap-4">
          <Input
            v-model="formData.email"
            label="Email"
            type="email"
            placeholder="john.doe@university.edu"
            :error="errors.email"
            required
          />
          <Input
            v-model="formData.faculty_id"
            label="Faculty ID"
            placeholder="Auto-generated if empty"
            :error="errors.faculty_id"
          />
        </div>

        <div class="grid grid-cols-2 gap-4">
          <Input
            v-model="formData.phone"
            label="Phone"
            placeholder="+256 XXX XXX XXX"
            :error="errors.phone"
          />
          <Input
            v-model="formData.office_phone"
            label="Office Phone"
            placeholder="+256 XXX XXX XXX"
            :error="errors.office_phone"
          />
        </div>

        <div class="grid grid-cols-3 gap-4">
          <Input
            v-model="formData.highest_degree"
            label="Highest Degree"
            placeholder="Ph.D."
            :error="errors.highest_degree"
          />
          <Input
            v-model="formData.degree_field"
            label="Degree Field"
            placeholder="Computer Science"
            :error="errors.degree_field"
          />
          <Input
            v-model.number="formData.degree_year"
            label="Degree Year"
            type="number"
            placeholder="2010"
            :error="errors.degree_year"
          />
        </div>

        <div class="grid grid-cols-2 gap-4">
          <Select
            v-model="formData.employment_type"
            label="Employment Type"
            :options="employmentTypeOptions"
            :error="errors.employment_type"
            required
          />
          <Input
            v-model="formData.hire_date"
            label="Hire Date"
            type="date"
            :error="errors.hire_date"
            required
          />
        </div>

        <div class="grid grid-cols-3 gap-4">
          <Select
            v-model="formData.current_rank_id"
            label="Current Rank"
            :options="rankOptions"
            :error="errors.current_rank_id"
            required
          />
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

        <div class="grid grid-cols-2 gap-4">
          <div class="flex items-center">
            <input
              v-model="formData.is_tenured"
              type="checkbox"
              id="is_tenured"
              class="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
            />
            <label for="is_tenured" class="ml-2 block text-sm text-gray-900">Is Tenured</label>
          </div>
          <Select
            v-model="formData.status"
            label="Status"
            :options="statusOptions"
            :error="errors.status"
            required
          />
        </div>

        <Textarea
          v-model="formData.research_interests"
          label="Research Interests"
          placeholder="Enter research interests..."
          :error="errors.research_interests"
          rows="3"
        />

        <!-- Department Assignment Section -->
        <div class="border-t pt-4">
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Assign to Department(s)</h3>
          
          <div class="space-y-3">
            <div v-for="(appointment, index) in formData.appointments" :key="index" class="border rounded-lg p-4 bg-gray-50">
              <div class="grid grid-cols-3 gap-4 mb-3">
                <Select
                  v-model="appointment.school_id"
                  label="School"
                  :options="schoolOptions"
                  placeholder="Select School"
                  @update:modelValue="() => updateDepartmentsForSchool(index)"
                />
                <Select
                  v-model="appointment.department_id"
                  label="Department"
                  :options="getDepartmentOptionsForSchool(appointment.school_id)"
                  placeholder="Select Department"
                  :disabled="!appointment.school_id"
                />
                <Select
                  v-model="appointment.appointment_type"
                  label="Appointment Type"
                  :options="appointmentTypeOptions"
                />
              </div>
              <div class="grid grid-cols-2 gap-4">
                <Input
                  v-model.number="appointment.percentage"
                  label="Percentage"
                  type="number"
                  min="0"
                  max="100"
                  placeholder="100"
                />
                <Input
                  v-model="appointment.start_date"
                  label="Start Date"
                  type="date"
                />
              </div>
              <button
                v-if="formData.appointments.length > 1"
                type="button"
                @click="removeAppointment(index)"
                class="mt-2 text-sm text-red-600 hover:text-red-800"
              >
                Remove Appointment
              </button>
            </div>
            <button
              type="button"
              @click="addAppointment"
              class="text-sm text-indigo-600 hover:text-indigo-800 font-medium"
            >
              + Add Another Department
            </button>
          </div>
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
  name: 'Faculty',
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
    const faculty = ref([])
    const schools = ref([])
    const departments = ref([])
    const ranks = ref([])
    const showCreateModal = ref(false)
    const editingFaculty = ref(null)
    const viewingFaculty = ref(null)
    const deletingFaculty = ref(null)
    const successMessage = ref('')
    const errors = reactive({})

    const formData = reactive({
      first_name: '',
      last_name: '',
      middle_name: '',
      preferred_name: '',
      email: '',
      faculty_id: '',
      phone: '',
      office_phone: '',
      highest_degree: '',
      degree_field: '',
      degree_year: null,
      employment_type: 'full_time',
      hire_date: '',
      current_rank_id: '',
      building: '',
      office_number: '',
      is_tenured: false,
      status: 'active',
      research_interests: '',
      appointments: [
        {
          school_id: '',
          department_id: '',
          appointment_type: 'primary',
          percentage: 100,
          start_date: new Date().toISOString().split('T')[0]
        }
      ]
    })

    const employmentTypeOptions = [
      { value: 'full_time', label: 'Full-Time' },
      { value: 'part_time', label: 'Part-Time' },
      { value: 'adjunct', label: 'Adjunct' },
      { value: 'visiting', label: 'Visiting' },
      { value: 'emeritus', label: 'Emeritus' }
    ]

    const statusOptions = [
      { value: 'active', label: 'Active' },
      { value: 'on_leave', label: 'On Leave' },
      { value: 'sabbatical', label: 'Sabbatical' },
      { value: 'retired', label: 'Retired' },
      { value: 'inactive', label: 'Inactive' }
    ]

    const appointmentTypeOptions = [
      { value: 'primary', label: 'Primary Appointment' },
      { value: 'joint', label: 'Joint Appointment' },
      { value: 'courtesy', label: 'Courtesy Appointment' },
      { value: 'affiliate', label: 'Affiliate' }
    ]

    const schoolOptions = computed(() => {
      return schools.value.map(s => ({
        value: s.id,
        label: `${s.code} - ${s.name}`
      }))
    })

    const rankOptions = computed(() => {
      return ranks.value.map(r => ({
        value: r.id,
        label: r.name
      }))
    })

    const getDepartmentOptionsForSchool = (schoolId) => {
      if (!schoolId) return []
      const schoolDepts = departments.value.filter(d => d.school === schoolId)
      return schoolDepts.map(d => ({
        value: d.id,
        label: `${d.code} - ${d.name}`
      }))
    }

    const addAppointment = () => {
      formData.appointments.push({
        school_id: '',
        department_id: '',
        appointment_type: 'primary',
        percentage: 100,
        start_date: new Date().toISOString().split('T')[0]
      })
    }

    const removeAppointment = (index) => {
      formData.appointments.splice(index, 1)
    }

    const updateDepartmentsForSchool = (index) => {
      formData.appointments[index].department_id = ''
    }

    const columns = [
      {
        key: 'faculty_id',
        header: 'Faculty ID',
        render: (value) => `<span class="font-mono font-semibold text-gray-900">${value}</span>`
      },
      {
        key: 'first_name',
        header: 'Name',
        render: (value, row) => {
          const firstName = value || row.user?.first_name || ''
          const lastName = row.last_name || row.user?.last_name || ''
          const email = row.email || row.user?.email || ''
          const initials = `${firstName.charAt(0) || ''}${lastName.charAt(0) || ''}`
          return `
            <div class="flex items-center">
              <div class="w-10 h-10 bg-purple-100 rounded-full flex items-center justify-center mr-3">
                <span class="text-purple-600 text-sm font-bold">${initials}</span>
              </div>
              <div>
                <div class="font-medium text-gray-900">${firstName} ${lastName}</div>
                <div class="text-sm text-gray-500">${email}</div>
              </div>
            </div>
          `
        }
      },
      {
        key: 'current_rank',
        header: 'Rank',
        render: (value) => value?.name || 'N/A'
      },
      {
        key: 'departments',
        header: 'Departments',
        render: (value, row) => {
          const appointments = row.appointments || []
          if (appointments.length === 0) return '<span class="text-gray-400">Not assigned</span>'
          const deptCodes = appointments
            .filter(apt => apt.is_active)
            .map(apt => apt.department_code || apt.department?.code || '')
            .filter(Boolean)
          return deptCodes.length > 0 ? deptCodes.join(', ') : 'N/A'
        }
      },
      {
        key: 'employment_type',
        header: 'Employment',
        render: (value) => value || 'N/A'
      },
      {
        key: 'status',
        header: 'Status',
        render: (value) => {
          const statusColors = {
            active: 'bg-green-100 text-green-800',
            on_leave: 'bg-yellow-100 text-yellow-800',
            sabbatical: 'bg-blue-100 text-blue-800',
            retired: 'bg-gray-100 text-gray-800',
            inactive: 'bg-red-100 text-red-800'
          }
          const color = statusColors[value] || 'bg-gray-100 text-gray-800'
          return `<span class="px-2 py-1 text-xs font-semibold rounded-full ${color}">${value || 'N/A'}</span>`
        }
      }
    ]

    const actions = (member) => {
      return `
        <div class="flex space-x-2">
          <button onclick="window.viewFaculty('${member.id}')" class="text-blue-600 hover:text-blue-900 font-medium">View</button>
          <button onclick="window.editFaculty('${member.id}')" class="text-indigo-600 hover:text-indigo-900 font-medium">Edit</button>
          <button onclick="window.deleteFaculty('${member.id}')" class="text-red-600 hover:text-red-900 font-medium">Delete</button>
        </div>
      `
    }

    const loadFaculty = async () => {
      loading.value = true
      try {
        const response = await api.get('/academics/v1/faculty/', {
          params: {
            page_size: 1000  // Get all faculty
          }
        })
        const facultyList = response.data.results || response.data || []
        // Load appointments for each faculty member
        const facultyWithAppointments = await Promise.all(
          facultyList.map(async (fac) => {
            try {
              const aptResponse = await api.get(`/academics/v1/faculty/${fac.id}/appointments/`)
              return {
                ...fac,
                appointments: aptResponse.data || []
              }
            } catch (error) {
              return {
                ...fac,
                appointments: []
              }
            }
          })
        )
        faculty.value = facultyWithAppointments
      } catch (error) {
        console.error('Error loading faculty:', error)
        faculty.value = []
      } finally {
        loading.value = false
      }
    }

    const loadSchools = async () => {
      try {
        const response = await api.get('/academics/v1/schools/')
        schools.value = response.data.results || response.data || []
      } catch (error) {
        console.error('Error loading schools:', error)
      }
    }

    const loadDepartments = async () => {
      try {
        const response = await api.get('/academics/v1/departments/')
        departments.value = response.data.results || response.data || []
      } catch (error) {
        console.error('Error loading departments:', error)
      }
    }

    const loadRanks = async () => {
      try {
        const response = await api.get('/academics/v1/faculty-ranks/')
        ranks.value = response.data.results || response.data || []
      } catch (error) {
        console.error('Error loading ranks:', error)
      }
    }

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        // Create faculty member - serializer will handle user creation automatically
        const facultyData = {
          email_input: formData.email,
          first_name_input: formData.first_name,
          last_name_input: formData.last_name,
          first_name: formData.first_name,
          last_name: formData.last_name,
          middle_name: formData.middle_name || '',
          preferred_name: formData.preferred_name || '',
          faculty_id: formData.faculty_id || undefined,
          phone: formData.phone || '',
          office_phone: formData.office_phone || '',
          highest_degree: formData.highest_degree || '',
          degree_field: formData.degree_field || '',
          degree_year: formData.degree_year || null,
          degree_institution: '',
          employment_type: formData.employment_type,
          hire_date: formData.hire_date,
          current_rank: formData.current_rank_id,
          building: formData.building || '',
          office_number: formData.office_number || '',
          is_tenured: formData.is_tenured,
          status: formData.status,
          research_interests: formData.research_interests || ''
        }

        const facultyResponse = editingFaculty.value
          ? await api.patch(`/academics/v1/faculty/${editingFaculty.value.id}/`, facultyData)
          : await api.post('/academics/v1/faculty/', facultyData)

        const facultyId = facultyResponse.data.id

        // Handle appointments
        if (editingFaculty.value) {
          // When editing, get existing appointments and update/delete/create as needed
          const existingAppointments = editingFaculty.value.appointments || []
          const existingAppointmentIds = existingAppointments.map(apt => apt.id).filter(Boolean)
          
          // Delete appointments that are no longer in the form
          for (const existingApt of existingAppointments) {
            const stillExists = formData.appointments.some(
              apt => apt.department_id && apt.department_id === existingApt.department?.id
            )
            if (!stillExists && existingApt.id) {
              try {
                await api.patch(`/academics/v1/faculty-appointments/${existingApt.id}/`, { is_active: false })
              } catch (error) {
                console.error('Error deactivating appointment:', error)
              }
            }
          }

          // Update or create appointments
          for (const appointment of formData.appointments) {
            if (appointment.department_id) {
              const existingApt = existingAppointments.find(
                apt => apt.department?.id === appointment.department_id
              )
              
              if (existingApt && existingApt.id) {
                // Update existing appointment
                await api.patch(`/academics/v1/faculty-appointments/${existingApt.id}/`, {
                  appointment_type: appointment.appointment_type,
                  percentage: appointment.percentage || 100,
                  start_date: appointment.start_date || new Date().toISOString().split('T')[0],
                  is_active: true
                })
              } else {
                // Create new appointment
                await api.post('/academics/v1/faculty-appointments/', {
                  faculty: facultyId,
                  department: appointment.department_id,
                  appointment_type: appointment.appointment_type,
                  percentage: appointment.percentage || 100,
                  start_date: appointment.start_date || new Date().toISOString().split('T')[0],
                  is_active: true
                })
              }
            }
          }
        } else {
          // When creating, just create new appointments
          for (const appointment of formData.appointments) {
            if (appointment.department_id) {
              await api.post('/academics/v1/faculty-appointments/', {
                faculty: facultyId,
                department: appointment.department_id,
                appointment_type: appointment.appointment_type,
                percentage: appointment.percentage || 100,
                start_date: appointment.start_date || new Date().toISOString().split('T')[0],
                is_active: true
              })
            }
          }
        }

        successMessage.value = editingFaculty.value
          ? 'Faculty member updated successfully!'
          : 'Faculty member created successfully!'
        
        setTimeout(() => {
          successMessage.value = ''
        }, 5000)

        closeModal()
        loadFaculty()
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
        if (key === 'appointments') {
          formData[key] = [{
            school_id: '',
            department_id: '',
            appointment_type: 'primary',
            percentage: 100,
            start_date: new Date().toISOString().split('T')[0]
          }]
        } else {
          formData[key] = key === 'is_tenured' ? false : ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    window.viewFaculty = (id) => {
      const member = faculty.value.find(f => f.id === id)
      if (member) {
        viewingFaculty.value = member
      }
    }

    window.editFaculty = async (id) => {
      const member = faculty.value.find(f => f.id === id)
      if (member) {
        // Load full faculty details including appointments if not already loaded
        try {
          const response = await api.get(`/academics/v1/faculty/${id}/`)
          const fullMember = response.data
          
          // Load appointments
          try {
            const aptResponse = await api.get(`/academics/v1/faculty/${id}/appointments/`)
            fullMember.appointments = aptResponse.data || []
          } catch (error) {
            fullMember.appointments = []
          }
          
          editingFaculty.value = fullMember
          
          // Populate form with member data
          formData.first_name = fullMember.first_name || fullMember.user?.first_name || ''
          formData.last_name = fullMember.last_name || fullMember.user?.last_name || ''
          formData.middle_name = fullMember.middle_name || ''
          formData.preferred_name = fullMember.preferred_name || ''
          formData.email = fullMember.email || fullMember.user?.email || ''
          formData.faculty_id = fullMember.faculty_id || ''
          formData.phone = fullMember.phone || ''
          formData.office_phone = fullMember.office_phone || ''
          formData.highest_degree = fullMember.highest_degree || ''
          formData.degree_field = fullMember.degree_field || ''
          formData.degree_year = fullMember.degree_year || null
          formData.employment_type = fullMember.employment_type || 'full_time'
          formData.hire_date = fullMember.hire_date || ''
          formData.current_rank_id = fullMember.current_rank?.id || fullMember.current_rank || ''
          formData.building = fullMember.building || ''
          formData.office_number = fullMember.office_number || ''
          formData.is_tenured = fullMember.is_tenured || false
          formData.status = fullMember.status || 'active'
          formData.research_interests = fullMember.research_interests || ''
          
          // Load appointments
          if (fullMember.appointments && fullMember.appointments.length > 0) {
            formData.appointments = fullMember.appointments
              .filter(apt => apt.is_active)
              .map(apt => ({
                id: apt.id,
                school_id: apt.department?.school?.id || apt.school_id || '',
                department_id: apt.department?.id || apt.department || '',
                appointment_type: apt.appointment_type || 'primary',
                percentage: apt.percentage || 100,
                start_date: apt.start_date ? apt.start_date.split('T')[0] : new Date().toISOString().split('T')[0]
              }))
          } else {
            formData.appointments = [{
              school_id: '',
              department_id: '',
              appointment_type: 'primary',
              percentage: 100,
              start_date: new Date().toISOString().split('T')[0]
            }]
          }
        } catch (error) {
          console.error('Error loading faculty details:', error)
          // Fallback to using member data if API call fails
          editingFaculty.value = member
        }
      }
    }

    window.deleteFaculty = async (id) => {
      const member = faculty.value.find(f => f.id === id)
      if (member && confirm(`Are you sure you want to delete ${member.first_name} ${member.last_name}? This action cannot be undone.`)) {
        deletingFaculty.value = id
        try {
          await api.delete(`/academics/v1/faculty/${id}/`)
          successMessage.value = 'Faculty member deleted successfully!'
          setTimeout(() => {
            successMessage.value = ''
          }, 5000)
          loadFaculty()
        } catch (error) {
          console.error('Error deleting faculty:', error)
          alert('Error deleting faculty member. Please try again.')
        } finally {
          deletingFaculty.value = null
        }
      }
    }

    onMounted(() => {
      loadFaculty()
      loadSchools()
      loadDepartments()
      loadRanks()
    })

      return {
      loading,
      submitting,
      faculty,
      showCreateModal,
      editingFaculty,
      viewingFaculty,
      deletingFaculty,
      formData,
      errors,
      successMessage,
      columns,
      actions,
      employmentTypeOptions,
      statusOptions,
      appointmentTypeOptions,
      schoolOptions,
      rankOptions,
      getDepartmentOptionsForSchool,
      addAppointment,
      removeAppointment,
      updateDepartmentsForSchool,
      handleSubmit,
      closeModal,
      loadFaculty
    }
  }
}
</script>
