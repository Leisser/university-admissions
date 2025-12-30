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
        <h1 class="text-2xl font-bold text-gray-900">Staff Members</h1>
        <p class="text-gray-600">Manage non-academic staff (administrative, support, etc.)</p>
      </div>
      <div class="flex space-x-3">
        <ButtonComponent variant="secondary" @click="loadStaff" :loading="loading">Refresh</ButtonComponent>
        <ButtonComponent @click="showCreateModal = true">Add Staff Member</ButtonComponent>
      </div>
    </div>

    <!-- Staff Table -->
    <Card>
      <DataTable :columns="columns" :data="staff" :loading="loading" :actions="actions" />
    </Card>

    <!-- View Details Modal -->
    <Modal :is-open="!!viewingStaff" title="Staff Member Details" size="lg" @close="viewingStaff = null">
      <div v-if="viewingStaff" class="space-y-6">
        <!-- Personal Information -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Personal Information</h3>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-sm font-medium text-gray-500">Staff ID</label>
              <p class="text-gray-900 font-mono">{{ viewingStaff.staff_id }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Full Name</label>
              <p class="text-gray-900">{{ viewingStaff.first_name }} {{ viewingStaff.middle_name }} {{ viewingStaff.last_name }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Email</label>
              <p class="text-gray-900">{{ viewingStaff.email || viewingStaff.user?.email || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Phone</label>
              <p class="text-gray-900">{{ viewingStaff.phone || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Office Phone</label>
              <p class="text-gray-900">{{ viewingStaff.office_phone || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Office</label>
              <p class="text-gray-900">{{ viewingStaff.building || '' }} {{ viewingStaff.office_number || '' }}</p>
            </div>
          </div>
        </div>

        <!-- Employment Information -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Employment Information</h3>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-sm font-medium text-gray-500">Staff Type</label>
              <p class="text-gray-900">{{ viewingStaff.staff_type || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Position</label>
              <p class="text-gray-900">{{ viewingStaff.position || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Department</label>
              <p class="text-gray-900">{{ viewingStaff.department || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Employment Type</label>
              <p class="text-gray-900">{{ viewingStaff.employment_type || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Hire Date</label>
              <p class="text-gray-900">{{ viewingStaff.hire_date ? new Date(viewingStaff.hire_date).toLocaleDateString() : 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Supervisor</label>
              <p class="text-gray-900">{{ viewingStaff.supervisor_name || 'N/A' }}</p>
            </div>
            <div>
              <label class="text-sm font-medium text-gray-500">Status</label>
              <span :class="{
                'px-2 py-1 text-xs font-semibold rounded-full': true,
                'bg-green-100 text-green-800': viewingStaff.status === 'active',
                'bg-yellow-100 text-yellow-800': viewingStaff.status === 'on_leave',
                'bg-red-100 text-red-800': viewingStaff.status === 'suspended' || viewingStaff.status === 'terminated',
                'bg-gray-100 text-gray-800': viewingStaff.status === 'inactive'
              }">
                {{ viewingStaff.status || 'N/A' }}
              </span>
            </div>
          </div>
        </div>

        <!-- Notes -->
        <div v-if="viewingStaff.notes">
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Notes</h3>
          <p class="text-gray-700">{{ viewingStaff.notes }}</p>
        </div>
      </div>
    </Modal>

    <!-- Create/Edit Staff Modal -->
    <Modal
      :is-open="showCreateModal || !!editingStaff"
      :title="editingStaff ? 'Edit Staff Member' : 'Create Staff Member'"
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
            v-model="formData.staff_id"
            label="Staff ID"
            placeholder="Auto-generated if empty"
            :error="errors.staff_id"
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
          <Select
            v-model="formData.staff_type"
            label="Staff Type"
            :options="staffTypeOptions"
            :error="errors.staff_type"
            required
          />
          <Input
            v-model="formData.position"
            label="Position/Job Title"
            placeholder="Administrative Assistant"
            :error="errors.position"
            required
          />
          <Input
            v-model="formData.department"
            label="Department/Office"
            placeholder="Registrar's Office"
            :error="errors.department"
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
            v-model="formData.supervisor_id"
            label="Supervisor (Optional)"
            :options="supervisorOptions"
            :error="errors.supervisor"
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
          <Select
            v-model="formData.status"
            label="Status"
            :options="statusOptions"
            :error="errors.status"
            required
          />
          <Input
            v-model="formData.termination_date"
            label="Termination Date (if applicable)"
            type="date"
            :error="errors.termination_date"
          />
        </div>

        <Textarea
          v-model="formData.notes"
          label="Notes"
          placeholder="Additional notes about this staff member..."
          :error="errors.notes"
          rows="3"
        />

        <div class="flex justify-end space-x-3 pt-4 border-t">
          <ButtonComponent type="button" variant="outline" @click="closeModal">Cancel</ButtonComponent>
          <ButtonComponent type="submit" :loading="submitting">
            {{ editingStaff ? 'Update Staff' : 'Create Staff' }}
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
  name: 'Staff',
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
    const staff = ref([])
    const showCreateModal = ref(false)
    const editingStaff = ref(null)
    const viewingStaff = ref(null)
    const successMessage = ref('')
    const errors = reactive({})

    const formData = reactive({
      first_name: '',
      last_name: '',
      middle_name: '',
      preferred_name: '',
      email: '',
      staff_id: '',
      phone: '',
      office_phone: '',
      staff_type: 'administrative',
      position: '',
      department: '',
      employment_type: 'full_time',
      hire_date: '',
      termination_date: '',
      building: '',
      office_number: '',
      supervisor_id: '',
      status: 'active',
      notes: ''
    })

    const staffTypeOptions = [
      { value: 'administrative', label: 'Administrative' },
      { value: 'support', label: 'Support' },
      { value: 'technical', label: 'Technical' },
      { value: 'maintenance', label: 'Maintenance' },
      { value: 'security', label: 'Security' },
      { value: 'library', label: 'Library' },
      { value: 'it', label: 'IT Support' },
      { value: 'finance', label: 'Finance' },
      { value: 'hr', label: 'Human Resources' },
      { value: 'other', label: 'Other' }
    ]

    const employmentTypeOptions = [
      { value: 'full_time', label: 'Full-Time' },
      { value: 'part_time', label: 'Part-Time' },
      { value: 'contract', label: 'Contract' },
      { value: 'temporary', label: 'Temporary' },
      { value: 'volunteer', label: 'Volunteer' }
    ]

    const statusOptions = [
      { value: 'active', label: 'Active' },
      { value: 'on_leave', label: 'On Leave' },
      { value: 'suspended', label: 'Suspended' },
      { value: 'terminated', label: 'Terminated' },
      { value: 'inactive', label: 'Inactive' }
    ]

    const supervisorOptions = computed(() => {
      const options = [{ value: '', label: 'None' }]
      staff.value.forEach(s => {
        if (s.id !== editingStaff.value?.id && s.status === 'active') {
          options.push({
            value: s.id,
            label: `${s.first_name} ${s.last_name} (${s.position || ''})`
          })
        }
      })
      return options
    })

    const columns = [
      {
        key: 'staff_id',
        header: 'Staff ID',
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
              <div class="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center mr-3">
                <span class="text-blue-600 text-sm font-bold">${initials}</span>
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
        key: 'position',
        header: 'Position',
        render: (value) => value || 'N/A'
      },
      {
        key: 'department',
        header: 'Department',
        render: (value) => value || 'N/A'
      },
      {
        key: 'staff_type',
        header: 'Staff Type',
        render: (value) => value || 'N/A'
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
            suspended: 'bg-red-100 text-red-800',
            terminated: 'bg-red-100 text-red-800',
            inactive: 'bg-gray-100 text-gray-800'
          }
          const color = statusColors[value] || 'bg-gray-100 text-gray-800'
          return `<span class="px-2 py-1 text-xs font-semibold rounded-full ${color}">${value || 'N/A'}</span>`
        }
      }
    ]

    const actions = (member) => {
      return `
        <div class="flex space-x-2">
          <button onclick="window.viewStaff('${member.id}')" class="text-blue-600 hover:text-blue-900 font-medium">View</button>
          <button onclick="window.editStaff('${member.id}')" class="text-indigo-600 hover:text-indigo-900 font-medium">Edit</button>
          <button onclick="window.deleteStaff('${member.id}')" class="text-red-600 hover:text-red-900 font-medium">Delete</button>
        </div>
      `
    }

    const loadStaff = async () => {
      loading.value = true
      try {
        const response = await api.get('/api/core/staff/', {
          params: {
            page_size: 1000
          }
        })
        staff.value = response.data.results || response.data || []
      } catch (error) {
        console.error('Error loading staff:', error)
        staff.value = []
      } finally {
        loading.value = false
      }
    }

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        const staffData = {
          email_input: formData.email,
          first_name_input: formData.first_name,
          last_name_input: formData.last_name,
          first_name: formData.first_name,
          last_name: formData.last_name,
          middle_name: formData.middle_name || '',
          preferred_name: formData.preferred_name || '',
          staff_id: formData.staff_id || undefined,
          phone: formData.phone || '',
          office_phone: formData.office_phone || '',
          staff_type: formData.staff_type,
          position: formData.position,
          department: formData.department || '',
          employment_type: formData.employment_type,
          hire_date: formData.hire_date,
          termination_date: formData.termination_date || null,
          building: formData.building || '',
          office_number: formData.office_number || '',
          supervisor: formData.supervisor_id || null,
          status: formData.status,
          notes: formData.notes || ''
        }

        if (editingStaff.value) {
          await api.patch(`/api/core/staff/${editingStaff.value.id}/`, staffData)
          successMessage.value = 'Staff member updated successfully!'
        } else {
          await api.post('/api/core/staff/', staffData)
          successMessage.value = 'Staff member created successfully!'
        }

        setTimeout(() => {
          successMessage.value = ''
        }, 5000)

        closeModal()
        loadStaff()
      } catch (error) {
        console.error('Error creating/updating staff:', error)
        if (error.response?.data) {
          Object.assign(errors, error.response.data)
        }
      } finally {
        submitting.value = false
      }
    }

    const closeModal = () => {
      showCreateModal.value = false
      editingStaff.value = null
      Object.keys(formData).forEach(key => {
        formData[key] = key === 'staff_type' ? 'administrative' : key === 'employment_type' ? 'full_time' : key === 'status' ? 'active' : ''
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    window.viewStaff = (id) => {
      const member = staff.value.find(s => s.id === id)
      if (member) {
        viewingStaff.value = member
      }
    }

    window.editStaff = async (id) => {
      const member = staff.value.find(s => s.id === id)
      if (member) {
        try {
          const response = await api.get(`/api/core/staff/${id}/`)
          const fullMember = response.data
          editingStaff.value = fullMember

          formData.first_name = fullMember.first_name || ''
          formData.last_name = fullMember.last_name || ''
          formData.middle_name = fullMember.middle_name || ''
          formData.preferred_name = fullMember.preferred_name || ''
          formData.email = fullMember.email || fullMember.user?.email || ''
          formData.staff_id = fullMember.staff_id || ''
          formData.phone = fullMember.phone || ''
          formData.office_phone = fullMember.office_phone || ''
          formData.staff_type = fullMember.staff_type || 'administrative'
          formData.position = fullMember.position || ''
          formData.department = fullMember.department || ''
          formData.employment_type = fullMember.employment_type || 'full_time'
          formData.hire_date = fullMember.hire_date || ''
          formData.termination_date = fullMember.termination_date || ''
          formData.building = fullMember.building || ''
          formData.office_number = fullMember.office_number || ''
          formData.supervisor_id = fullMember.supervisor?.id || ''
          formData.status = fullMember.status || 'active'
          formData.notes = fullMember.notes || ''
        } catch (error) {
          console.error('Error loading staff details:', error)
          editingStaff.value = member
        }
      }
    }

    window.deleteStaff = async (id) => {
      const member = staff.value.find(s => s.id === id)
      if (member && confirm(`Are you sure you want to delete ${member.first_name} ${member.last_name}? This action cannot be undone.`)) {
        try {
          await api.delete(`/api/core/staff/${id}/`)
          successMessage.value = 'Staff member deleted successfully!'
          setTimeout(() => {
            successMessage.value = ''
          }, 5000)
          loadStaff()
        } catch (error) {
          console.error('Error deleting staff:', error)
          alert('Error deleting staff member. Please try again.')
        }
      }
    }

    onMounted(() => {
      loadStaff()
    })

    return {
      loading,
      submitting,
      staff,
      showCreateModal,
      editingStaff,
      viewingStaff,
      formData,
      errors,
      successMessage,
      columns,
      actions,
      staffTypeOptions,
      employmentTypeOptions,
      statusOptions,
      supervisorOptions,
      handleSubmit,
      closeModal,
      loadStaff
    }
  }
}
</script>


