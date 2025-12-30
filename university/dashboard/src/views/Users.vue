<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">User Management</h1>
        <p class="text-gray-600">Manage system users and their accounts</p>
      </div>
      <Button @click="showCreateModal = true"> Create User </Button>
    </div>

    <!-- Filters -->
    <Card>
      <div class="p-6">
        <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Select
            v-model="filters.university_id"
            label="University"
            :options="universityOptions"
            placeholder="All Universities"
          />
          <Select
            v-model="filters.role_id"
            label="Role"
            :options="roleOptions"
            placeholder="All Roles"
          />
          <Input v-model="filters.search" label="Search" placeholder="Search by name or email" />
          <div class="flex items-end">
            <Button @click="applyFilters" class="w-full"> Apply Filters </Button>
          </div>
        </div>
      </div>
    </Card>

    <!-- Users Table -->
    <Card>
      <DataTable :columns="columns" :data="users" :loading="loading" :actions="actions" />
    </Card>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingUser"
      :title="editingUser ? 'Edit User' : 'Create User'"
      size="lg"
      @close="closeModal"
    >
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.first_name"
            label="First Name"
            placeholder="Enter first name"
            :error="errors.first_name"
            required
          />

          <Input
            v-model="formData.last_name"
            label="Last Name"
            placeholder="Enter last name"
            :error="errors.last_name"
            required
          />

          <Input
            v-model="formData.email"
            type="email"
            label="Email"
            placeholder="user@university.edu"
            :error="errors.email"
            required
          />

          <Input
            v-model="formData.phone"
            type="tel"
            label="Phone"
            placeholder="+256700000000"
            :error="errors.phone"
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Select
            v-model="formData.university_id"
            label="University Branch"
            :options="universityOptions"
            placeholder="Select University Branch"
            :error="errors.university_id"
            required
          />

          <Select
            v-model="formData.role_id"
            label="Role"
            :options="roleOptions"
            placeholder="Select Role"
            :error="errors.role_id"
            required
          />
        </div>

        <div v-if="!editingUser" class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.password"
            type="password"
            label="Password"
            placeholder="Enter password"
            :error="errors.password"
            :required="!editingUser"
          />

          <Input
            v-model="formData.confirm_password"
            type="password"
            label="Confirm Password"
            placeholder="Confirm password"
            :error="errors.confirm_password"
            :required="!editingUser"
          />
        </div>

        <div class="flex items-center">
          <input
            v-model="formData.is_active"
            type="checkbox"
            id="is_active"
            class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label for="is_active" class="ml-2 block text-sm text-gray-900"> Active User </label>
        </div>

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeModal"> Cancel </Button>
          <Button type="submit" :loading="submitting">
            {{ editingUser ? 'Update' : 'Create' }} User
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
  name: 'Users',
  components: {
    Card,
    Button,
    Input,
    Select,
    Modal,
    DataTable
  },
  setup() {
    const users = ref([])
    const loading = ref(true)
    const showCreateModal = ref(false)
    const editingUser = ref(null)
    const submitting = ref(false)
    const universityOptions = ref([])
    const roleOptions = ref([])

    const filters = reactive({
      university_id: '',
      role_id: '',
      search: ''
    })

    const formData = reactive({
      first_name: '',
      last_name: '',
      email: '',
      phone: '',
      university_id: '',
      role_id: '',
      password: '',
      confirm_password: '',
      is_active: true
    })

    const errors = reactive({})

    const columns = [
      {
        key: 'full_name',
        header: 'Name',
        render: (value, row) => `${row.first_name} ${row.last_name}`
      },
      {
        key: 'email',
        header: 'Email'
      },
      {
        key: 'phone',
        header: 'Phone'
      },
      {
        key: 'university_name',
        header: 'University'
      },
      {
        key: 'role_name',
        header: 'Role'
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

    const actions = user => `
      <div class="flex space-x-2">
        <button
          onclick="editUser('${user.id}')"
          class="text-primary-600 hover:text-primary-900"
        >
          Edit
        </button>
        <button
          onclick="resetPassword('${user.id}')"
          class="text-warning-600 hover:text-warning-900"
        >
          Reset Password
        </button>
        <button
          onclick="deleteUser('${user.id}')"
          class="text-red-600 hover:text-red-900"
        >
          Delete
        </button>
      </div>
    `

    const fetchUsers = async () => {
      loading.value = true
      try {
        const params = new URLSearchParams()
        if (filters.university_id) params.append('university_id', filters.university_id)
        if (filters.role_id) params.append('role_id', filters.role_id)
        if (filters.search) params.append('search', filters.search)

        const response = await api.get(`/users/?${params.toString()}`)
        users.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching users:', error)
      } finally {
        loading.value = false
      }
    }

    const fetchUniversities = async () => {
      try {
        const response = await api.get('/universities/')
        const universities = response.data.results || response.data
        universityOptions.value = [
          { value: '', label: 'All Universities' },
          ...universities.map(uni => ({ value: uni.id, label: uni.name }))
        ]
      } catch (error) {
        console.error('Error fetching universities:', error)
      }
    }

    const fetchRoles = async () => {
      try {
        const response = await api.get('/roles/')
        const roles = response.data.results || response.data
        roleOptions.value = [
          { value: '', label: 'All Roles' },
          ...roles.map(role => ({ value: role.id, label: role.name }))
        ]
      } catch (error) {
        console.error('Error fetching roles:', error)
      }
    }

    const applyFilters = () => {
      fetchUsers()
    }

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      // Validate password confirmation
      if (!editingUser.value && formData.password !== formData.confirm_password) {
        errors.confirm_password = 'Passwords do not match'
        submitting.value = false
        return
      }

      try {
        const url = editingUser.value ? `/users/${editingUser.value.id}/` : '/users/'
        const method = editingUser.value ? 'PUT' : 'POST'

        const data = { ...formData }
        if (editingUser.value) {
          delete data.password
          delete data.confirm_password
        }

        const response = await api({
          method,
          url,
          data
        })

        if (response.status === 200 || response.status === 201) {
          closeModal()
          fetchUsers()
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
      editingUser.value = null
      Object.keys(formData).forEach(key => {
        if (key === 'is_active') {
          formData[key] = true
        } else {
          formData[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editUser = id => {
      const user = users.value.find(u => u.id === id)
      if (user) {
        editingUser.value = user
        Object.assign(formData, user)
        showCreateModal.value = true
      }
    }

    const resetPassword = async id => {
      if (confirm("Are you sure you want to reset this user's password?")) {
        try {
          await api.post(`/users/${id}/reset-password/`)
          alert('Password reset email sent successfully')
        } catch (error) {
          console.error('Error resetting password:', error)
        }
      }
    }

    const deleteUser = async id => {
      if (confirm('Are you sure you want to delete this user?')) {
        try {
          await api.delete(`/users/${id}/`)
          fetchUsers()
        } catch (error) {
          console.error('Error deleting user:', error)
        }
      }
    }

    // Make functions available globally for inline onclick handlers
    window.editUser = editUser
    window.resetPassword = resetPassword
    window.deleteUser = deleteUser

    onMounted(() => {
      fetchUsers()
      fetchUniversities()
      fetchRoles()
    })

    return {
      users,
      loading,
      showCreateModal,
      editingUser,
      submitting,
      universityOptions,
      roleOptions,
      filters,
      formData,
      errors,
      columns,
      actions,
      applyFilters,
      handleSubmit,
      closeModal
    }
  }
}
</script>
