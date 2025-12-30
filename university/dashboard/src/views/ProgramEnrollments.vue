<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Program Enrollments</h1>
        <p class="text-gray-600">Manage student enrollments in programs</p>
      </div>
      <Button @click="showCreateModal = true"> Create Enrollment </Button>
    </div>

    <!-- Statistics Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
      <Card class="p-6">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center">
              <span class="text-blue-600 text-lg">📚</span>
            </div>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Total Enrollments</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.total_enrollments }}</p>
          </div>
        </div>
      </Card>

      <Card class="p-6">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-green-100 rounded-lg flex items-center justify-center">
              <span class="text-green-600 text-lg">✅</span>
            </div>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Active Enrollments</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.active_enrollments }}</p>
          </div>
        </div>
      </Card>

      <Card class="p-6">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-yellow-100 rounded-lg flex items-center justify-center">
              <span class="text-yellow-600 text-lg">⏳</span>
            </div>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Pending Enrollments</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.pending_enrollments }}</p>
          </div>
        </div>
      </Card>

      <Card class="p-6">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-purple-100 rounded-lg flex items-center justify-center">
              <span class="text-purple-600 text-lg">🎓</span>
            </div>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Graduated</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.graduated_enrollments }}</p>
          </div>
        </div>
      </Card>
    </div>

    <!-- Filters -->
    <Card>
      <div class="p-6">
        <div class="grid grid-cols-1 md:grid-cols-5 gap-4">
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
            v-model="filters.enrollment_status"
            label="Status"
            :options="enrollmentStatusOptions"
            placeholder="All Status"
          />
          <Select
            v-model="filters.enrollment_type"
            label="Type"
            :options="enrollmentTypeOptions"
            placeholder="All Types"
          />
          <div class="flex items-end">
            <Button @click="applyFilters" class="w-full"> Apply Filters </Button>
          </div>
        </div>
      </div>
    </Card>

    <!-- Program Enrollments Table -->
    <Card>
      <DataTable
        :columns="columns"
        :data="programEnrollments"
        :loading="loading"
        :actions="actions"
      />
    </Card>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingEnrollment"
      :title="editingEnrollment ? 'Edit Program Enrollment' : 'Create Program Enrollment'"
      size="lg"
      @close="closeModal"
    >
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Select
            v-model="formData.student_id"
            label="Student"
            :options="studentOptions"
            placeholder="Select Student"
            :error="errors.student_id"
            required
          />

          <Select
            v-model="formData.program_id"
            label="Program"
            :options="programOptions"
            placeholder="Select Program"
            :error="errors.program_id"
            required
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Select
            v-model="formData.intake_id"
            label="Intake"
            :options="intakeOptions"
            placeholder="Select Intake"
            :error="errors.intake_id"
            required
          />

          <Select
            v-model="formData.admission_id"
            label="Admission"
            :options="admissionOptions"
            placeholder="Select Admission"
            :error="errors.admission_id"
            required
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Select
            v-model="formData.enrollment_status"
            label="Enrollment Status"
            :options="enrollmentStatusOptions"
            placeholder="Select Status"
            :error="errors.enrollment_status"
            required
          />

          <Select
            v-model="formData.enrollment_type"
            label="Enrollment Type"
            :options="enrollmentTypeOptions"
            placeholder="Select Type"
            :error="errors.enrollment_type"
            required
          />
        </div>

        <Input
          v-model="formData.enrollment_date"
          type="date"
          label="Enrollment Date"
          :error="errors.enrollment_date"
          required
        />

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeModal"> Cancel </Button>
          <Button type="submit" :loading="submitting">
            {{ editingEnrollment ? 'Update' : 'Create' }} Enrollment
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
import Select from '@/components/ui/Select.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import api from '@/services/api'

export default {
  name: 'ProgramEnrollments',
  components: {
    Card,
    Button,
    Input,
    Select,
    Modal,
    DataTable
  },
  setup() {
    const programEnrollments = ref([])
    const loading = ref(true)
    const showCreateModal = ref(false)
    const editingEnrollment = ref(null)
    const submitting = ref(false)
    const programOptions = ref([])
    const intakeOptions = ref([])
    const studentOptions = ref([])
    const admissionOptions = ref([])

    const stats = ref({
      total_enrollments: 0,
      active_enrollments: 0,
      pending_enrollments: 0,
      graduated_enrollments: 0
    })

    const filters = reactive({
      program_id: '',
      intake_id: '',
      enrollment_status: '',
      enrollment_type: ''
    })

    const formData = reactive({
      student_id: '',
      program_id: '',
      intake_id: '',
      admission_id: '',
      enrollment_status: 'enrolled',
      enrollment_type: 'regular',
      enrollment_date: ''
    })

    const errors = reactive({})

    const enrollmentStatusOptions = [
      { value: '', label: 'All Status' },
      { value: 'pending', label: 'Pending Enrollment' },
      { value: 'enrolled', label: 'Enrolled' },
      { value: 'active', label: 'Active' },
      { value: 'suspended', label: 'Suspended' },
      { value: 'graduated', label: 'Graduated' },
      { value: 'withdrawn', label: 'Withdrawn' },
      { value: 'transferred', label: 'Transferred' },
      { value: 'deferred', label: 'Deferred' }
    ]

    const enrollmentTypeOptions = [
      { value: '', label: 'All Types' },
      { value: 'regular', label: 'Regular Enrollment' },
      { value: 'conditional', label: 'Conditional Enrollment' },
      { value: 'provisional', label: 'Provisional Enrollment' },
      { value: 'audit', label: 'Audit Enrollment' },
      { value: 'part_time', label: 'Part-time Enrollment' },
      { value: 'full_time', label: 'Full-time Enrollment' }
    ]

    const columns = [
      {
        key: 'student_name',
        header: 'Student'
      },
      {
        key: 'program_name',
        header: 'Program'
      },
      {
        key: 'intake_name',
        header: 'Intake'
      },
      {
        key: 'enrollment_status',
        header: 'Status',
        render: value => `
          <span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
            value === 'active'
              ? 'bg-green-100 text-green-800'
              : value === 'enrolled'
                ? 'bg-blue-100 text-blue-800'
                : value === 'pending'
                  ? 'bg-yellow-100 text-yellow-800'
                  : value === 'graduated'
                    ? 'bg-purple-100 text-purple-800'
                    : value === 'suspended'
                      ? 'bg-red-100 text-red-800'
                      : 'bg-gray-100 text-gray-800'
          }">
            ${value.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
          </span>
        `
      },
      {
        key: 'enrollment_type',
        header: 'Type',
        render: value => value.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())
      },
      {
        key: 'enrollment_date',
        header: 'Enrollment Date',
        render: value => new Date(value).toLocaleDateString()
      },
      {
        key: 'created_at',
        header: 'Created',
        render: value => new Date(value).toLocaleDateString()
      }
    ]

    const actions = enrollment => `
      <div class="flex space-x-2">
        <button
          onclick="editEnrollment('${enrollment.id}')"
          class="text-primary-600 hover:text-primary-900"
        >
          Edit
        </button>
        <button
          onclick="deleteEnrollment('${enrollment.id}')"
          class="text-red-600 hover:text-red-900"
        >
          Delete
        </button>
      </div>
    `

    const fetchProgramEnrollments = async () => {
      loading.value = true
      try {
        const params = new URLSearchParams()
        if (filters.program_id) params.append('program', filters.program_id)
        if (filters.intake_id) params.append('intake', filters.intake_id)
        if (filters.enrollment_status) params.append('enrollment_status', filters.enrollment_status)
        if (filters.enrollment_type) params.append('enrollment_type', filters.enrollment_type)

        const response = await api.get(`/admissions/program-enrollments/?${params}`)
        programEnrollments.value = response.data.results || response.data

        // Calculate statistics
        calculateStats()
      } catch (error) {
        console.error('Error fetching program enrollments:', error)
      } finally {
        loading.value = false
      }
    }

    const calculateStats = () => {
      const enrollments = programEnrollments.value
      stats.value = {
        total_enrollments: enrollments.length,
        active_enrollments: enrollments.filter(e => e.enrollment_status === 'active').length,
        pending_enrollments: enrollments.filter(e => e.enrollment_status === 'pending').length,
        graduated_enrollments: enrollments.filter(e => e.enrollment_status === 'graduated').length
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

    const fetchStudents = async () => {
      try {
        const response = await api.get('/admissions/students/')
        const students = response.data.results || response.data
        studentOptions.value = students.map(student => ({
          value: student.id,
          label: student.user_name || `${student.user?.first_name} ${student.user?.last_name}`
        }))
      } catch (error) {
        console.error('Error fetching students:', error)
      }
    }

    const fetchAdmissions = async () => {
      try {
        const response = await api.get('/admissions/intake-admissions/')
        const admissions = response.data.results || response.data
        admissionOptions.value = admissions.map(admission => ({
          value: admission.id,
          label: `${admission.user_name || 'Student'} - ${admission.program_intake_display || 'Program'}`
        }))
      } catch (error) {
        console.error('Error fetching admissions:', error)
      }
    }

    const applyFilters = () => {
      fetchProgramEnrollments()
    }

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        const url = editingEnrollment.value
          ? `/admissions/program-enrollments/${editingEnrollment.value.id}/`
          : '/admissions/program-enrollments/'
        const method = editingEnrollment.value ? 'PUT' : 'POST'

        const response = await api({
          method,
          url,
          data: formData
        })

        if (response.status === 200 || response.status === 201) {
          closeModal()
          fetchProgramEnrollments()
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
      editingEnrollment.value = null
      Object.keys(formData).forEach(key => {
        if (key === 'enrollment_status') {
          formData[key] = 'enrolled'
        } else if (key === 'enrollment_type') {
          formData[key] = 'regular'
        } else {
          formData[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editEnrollment = id => {
      const enrollment = programEnrollments.value.find(e => e.id === id)
      if (enrollment) {
        editingEnrollment.value = enrollment
        formData.student_id = enrollment.student_id || enrollment.student?.id
        formData.program_id = enrollment.program_id || enrollment.program?.id
        formData.intake_id = enrollment.intake_id || enrollment.intake?.id
        formData.admission_id = enrollment.admission_id || enrollment.admission?.id
        formData.enrollment_status = enrollment.enrollment_status || 'enrolled'
        formData.enrollment_type = enrollment.enrollment_type || 'regular'
        formData.enrollment_date = enrollment.enrollment_date || ''
        showCreateModal.value = true
      }
    }

    const deleteEnrollment = async id => {
      if (confirm('Are you sure you want to delete this enrollment?')) {
        try {
          await api.delete(`/admissions/program-enrollments/${id}/`)
          fetchProgramEnrollments()
        } catch (error) {
          console.error('Error deleting enrollment:', error)
        }
      }
    }

    // Make functions available globally for inline onclick handlers
    window.editEnrollment = editEnrollment
    window.deleteEnrollment = deleteEnrollment

    onMounted(() => {
      fetchProgramEnrollments()
      fetchPrograms()
      fetchIntakes()
      fetchStudents()
      fetchAdmissions()
    })

    return {
      programEnrollments,
      loading,
      showCreateModal,
      editingEnrollment,
      submitting,
      programOptions,
      intakeOptions,
      studentOptions,
      admissionOptions,
      stats,
      filters,
      formData,
      errors,
      enrollmentStatusOptions,
      enrollmentTypeOptions,
      columns,
      actions,
      applyFilters,
      handleSubmit,
      closeModal
    }
  }
}
</script>
