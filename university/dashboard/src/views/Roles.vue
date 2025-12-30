<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Role Management</h1>
        <p class="text-gray-600">Manage user roles and permissions</p>
      </div>
      <div class="flex space-x-3">
        <Button @click="showAssignAccountModal = true" variant="secondary">
          Assign Account to User
        </Button>
        <Button @click="showCreateModal = true"> Create Role </Button>
      </div>
    </div>

    <!-- Roles Table -->
    <Card>
      <DataTable :columns="columns" :data="roles" :loading="loading" :actions="actions" />
    </Card>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingRole"
      :title="editingRole ? 'Edit Role' : 'Create Role'"
      size="lg"
      @close="closeModal"
    >
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.name"
            label="Role Name"
            placeholder="e.g., Admissions Officer, Finance Manager"
            :error="errors.name"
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
        </div>

        <Textarea
          v-model="formData.description"
          label="Description"
          placeholder="Enter role description"
          :error="errors.description"
        />

        <!-- Permissions Selection -->
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2"> Permissions </label>
          <div
            class="grid grid-cols-1 md:grid-cols-2 gap-4 max-h-60 overflow-y-auto border border-gray-200 rounded-lg p-4"
          >
            <div v-for="permission in permissions" :key="permission.id" class="flex items-center">
              <input
                :id="`permission-${permission.id}`"
                v-model="selectedPermissions"
                :value="permission.id"
                type="checkbox"
                class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
              />
              <label :for="`permission-${permission.id}`" class="ml-2 block text-sm text-gray-900">
                {{ permission.name }}
              </label>
            </div>
          </div>
        </div>

        <div class="flex items-center">
          <input
            v-model="formData.is_active"
            type="checkbox"
            id="is_active"
            class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label for="is_active" class="ml-2 block text-sm text-gray-900"> Active Role </label>
        </div>

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeModal"> Cancel </Button>
          <Button type="submit" :loading="submitting">
            {{ editingRole ? 'Update' : 'Create' }} Role
          </Button>
        </div>
      </form>
    </Modal>

    <!-- Assign Account to User Modal -->
    <Modal
      :is-open="showAssignAccountModal"
      title="Assign Account to User"
      size="lg"
      @close="closeAssignAccountModal"
    >
      <div class="max-h-[70vh] overflow-y-auto">
        <form @submit.prevent="handleAssignAccountSubmit" class="space-y-6">
          <!-- General Errors -->
          <div
            v-if="assignAccountErrors.general"
            class="p-3 bg-red-50 border border-red-200 rounded-lg"
          >
            <p class="text-red-600 text-sm">{{ assignAccountErrors.general }}</p>
          </div>

          <!-- User Selection -->
          <div class="space-y-4">
            <h4 class="text-lg font-medium text-gray-900">Select User</h4>

            <MultiSelect
              v-model="assignAccountForm.user_id"
              label="Search and Select User"
              placeholder="Search by name, email, or phone number..."
              :options="userOptions"
              :error="assignAccountErrors.user_id"
              single-select
              searchable
              required
            />
          </div>

          <!-- Role and University Selection -->
          <div class="space-y-4">
            <h4 class="text-lg font-medium text-gray-900">Account Details</h4>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Select
                v-model="assignAccountForm.role_id"
                label="Role"
                :options="roleOptions"
                placeholder="Select Role"
                :error="assignAccountErrors.role_id"
                required
              />

              <Select
                v-model="assignAccountForm.university_id"
                label="University Branch"
                :options="universityOptions"
                placeholder="Select University Branch"
                :error="assignAccountErrors.university_id"
                required
              />
            </div>
          </div>

          <!-- Account Type and Additional Info -->
          <div class="space-y-4">
            <h4 class="text-lg font-medium text-gray-900">Account Information</h4>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Select
                v-model="assignAccountForm.account_type"
                label="Account Type"
                :options="accountTypeOptions"
                placeholder="Select Account Type"
                :error="assignAccountErrors.account_type"
                required
              />

              <Input
                v-model="assignAccountForm.department"
                label="Department"
                placeholder="Enter department (optional)"
                :error="assignAccountErrors.department"
              />
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input
                v-model="assignAccountForm.student_id"
                label="Student ID"
                placeholder="Enter student ID (if applicable)"
                :error="assignAccountErrors.student_id"
              />

              <Input
                v-model="assignAccountForm.employee_id"
                label="Employee ID"
                placeholder="Enter employee ID (if applicable)"
                :error="assignAccountErrors.employee_id"
              />
            </div>
          </div>

          <!-- Action Buttons -->
          <div class="flex justify-end space-x-3 pt-6 border-t border-gray-200">
            <Button
              type="button"
              variant="secondary"
              @click="closeAssignAccountModal"
              :disabled="assignAccountSubmitting"
            >
              Cancel
            </Button>
            <Button
              type="submit"
              :loading="assignAccountSubmitting"
              loading-text="Assigning Account..."
            >
              Assign Account
            </Button>
          </div>
        </form>
      </div>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Textarea from '@/components/ui/Textarea.vue'
import Select from '@/components/ui/Select.vue'
import MultiSelect from '@/components/ui/MultiSelect.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import api from '@/services/api'

export default {
  name: 'Roles',
  components: {
    Card,
    Button,
    Input,
    Textarea,
    Select,
    MultiSelect,
    Modal,
    DataTable
  },
  setup() {
    const roles = ref([])
    const permissions = ref([])
    const loading = ref(true)
    const showCreateModal = ref(false)
    const editingRole = ref(null)
    const submitting = ref(false)
    const universityOptions = ref([])
    const selectedPermissions = ref([])

    // Assign Account Modal State
    const showAssignAccountModal = ref(false)
    const assignAccountSubmitting = ref(false)
    const users = ref([])
    const assignAccountForm = reactive({
      user_id: [],
      role_id: '',
      university_id: '',
      account_type: 'staff',
      department: '',
      student_id: '',
      employee_id: ''
    })
    const assignAccountErrors = ref({})

    const formData = reactive({
      name: '',
      university_id: '',
      description: '',
      is_active: true
    })

    const errors = reactive({})

    const columns = [
      {
        key: 'name',
        header: 'Role Name'
      },
      {
        key: 'university_name',
        header: 'University'
      },
      {
        key: 'permissions_count',
        header: 'Permissions',
        render: value => `${value} permissions`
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

    const actions = role => `
      <div class="flex space-x-2">
        <button
          onclick="editRole('${role.id}')"
          class="text-primary-600 hover:text-primary-900"
        >
          Edit
        </button>
        <button
          onclick="deleteRole('${role.id}')"
          class="text-red-600 hover:text-red-900"
        >
          Delete
        </button>
      </div>
    `

    const fetchRoles = async () => {
      loading.value = true
      try {
        const response = await api.get('/roles/')
        roles.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching roles:', error)
      } finally {
        loading.value = false
      }
    }

    const fetchPermissions = async () => {
      try {
        const response = await api.get('/permissions/')
        permissions.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching permissions:', error)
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

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        const url = editingRole.value ? `/roles/${editingRole.value.id}/` : '/roles/'
        const method = editingRole.value ? 'PUT' : 'POST'

        const data = {
          ...formData,
          permissions: selectedPermissions.value
        }

        const response = await api({
          method,
          url,
          data
        })

        if (response.status === 200 || response.status === 201) {
          closeModal()
          fetchRoles()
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
      editingRole.value = null
      selectedPermissions.value = []
      Object.keys(formData).forEach(key => {
        if (key === 'is_active') {
          formData[key] = true
        } else {
          formData[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    // Assign Account Functions
    const fetchUsers = async () => {
      try {
        const response = await api.get('/users/')
        users.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching users:', error)
      }
    }

    const handleAssignAccountSubmit = async () => {
      assignAccountSubmitting.value = true
      Object.keys(assignAccountErrors.value).forEach(key => delete assignAccountErrors.value[key])

      try {
        // Prepare form data with user_id as single value
        const formData = {
          ...assignAccountForm,
          user_id: assignAccountForm.user_id[0] || assignAccountForm.user_id
        }

        const response = await api.post('/auth/assign-account-to-user/', formData)

        if (response.status === 201) {
          closeAssignAccountModal()
          // Optionally refresh roles or show success message
          console.log('Account assigned successfully:', response.data)
        }
      } catch (error) {
        console.error('Error assigning account:', error)
        if (error.response?.data) {
          Object.assign(assignAccountErrors.value, error.response.data)
        } else {
          assignAccountErrors.value.general = 'Failed to assign account. Please try again.'
        }
      } finally {
        assignAccountSubmitting.value = false
      }
    }

    const closeAssignAccountModal = () => {
      showAssignAccountModal.value = false
      Object.keys(assignAccountForm).forEach(key => {
        if (key === 'account_type') {
          assignAccountForm[key] = 'staff'
        } else if (key === 'user_id') {
          assignAccountForm[key] = []
        } else {
          assignAccountForm[key] = ''
        }
      })
      Object.keys(assignAccountErrors.value).forEach(key => delete assignAccountErrors.value[key])
    }

    const editRole = id => {
      const role = roles.value.find(r => r.id === id)
      if (role) {
        editingRole.value = role
        Object.assign(formData, role)
        selectedPermissions.value = role.permissions?.map(p => p.id) || []
        showCreateModal.value = true
      }
    }

    const deleteRole = async id => {
      if (confirm('Are you sure you want to delete this role?')) {
        try {
          await api.delete(`/roles/${id}/`)
          fetchRoles()
        } catch (error) {
          console.error('Error deleting role:', error)
        }
      }
    }

    // Computed properties for dropdowns
    const userOptions = computed(() => {
      return users.value.map(user => ({
        value: user.id,
        label: `${user.first_name} ${user.last_name} (${user.email})`,
        searchText:
          `${user.first_name} ${user.last_name} ${user.email} ${user.phone_number || ''}`.toLowerCase()
      }))
    })

    const roleOptions = computed(() => {
      return roles.value.map(role => ({
        value: role.id,
        label: `${role.name} - ${role.description}`
      }))
    })

    const accountTypeOptions = [
      { value: 'staff', label: 'Staff' },
      { value: 'student', label: 'Student' },
      { value: 'parent', label: 'Parent' },
      { value: 'applicant', label: 'Applicant' },
      { value: 'alumni', label: 'Alumni' }
    ]

    // Make functions available globally for inline onclick handlers
    window.editRole = editRole
    window.deleteRole = deleteRole

    onMounted(() => {
      fetchRoles()
      fetchPermissions()
      fetchUniversities()
      fetchUsers()
    })

    return {
      roles,
      permissions,
      loading,
      showCreateModal,
      editingRole,
      submitting,
      universityOptions,
      selectedPermissions,
      formData,
      errors,
      columns,
      actions,
      handleSubmit,
      closeModal,
      // Assign Account Modal
      showAssignAccountModal,
      assignAccountSubmitting,
      users,
      assignAccountForm,
      assignAccountErrors,
      userOptions,
      roleOptions,
      accountTypeOptions,
      fetchUsers,
      handleAssignAccountSubmit,
      closeAssignAccountModal
    }
  }
}
</script>
