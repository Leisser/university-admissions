<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Accounts and Roles</h1>
        <p class="text-gray-600">Manage university accounts and role assignments</p>
      </div>
    </div>

    <!-- Tabs Navigation -->
    <div class="border-b border-gray-200">
      <nav class="-mb-px flex space-x-8">
        <button
          @click="activeTab = 'accounts'"
          :class="[
            'py-2 px-1 border-b-2 font-medium text-sm transition-colors duration-200',
            activeTab === 'accounts'
              ? 'border-indigo-500 text-indigo-600'
              : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
          ]"
        >
          Accounts
        </button>
        <button
          @click="activeTab = 'roles'"
          :class="[
            'py-2 px-1 border-b-2 font-medium text-sm transition-colors duration-200',
            activeTab === 'roles'
              ? 'border-indigo-500 text-indigo-600'
              : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
          ]"
        >
          Roles
        </button>
      </nav>
    </div>

    <!-- Accounts Tab Content -->
    <div v-if="activeTab === 'accounts'" class="space-y-6">
      <!-- Accounts Header -->
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-lg font-medium text-gray-900">University Accounts</h2>
          <p class="text-sm text-gray-600">Manage all accounts for this university branch</p>
        </div>
        <Button @click="handleAssignAccountButtonClick" variant="secondary">
          Assign Account to User
        </Button>
      </div>

      <!-- Account Filters -->
      <Card>
        <div class="p-4">
          <h3 class="text-sm font-medium text-gray-900 mb-4">Filter Accounts</h3>
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <Input
              v-model="accountFilters.search"
              label="Search"
              placeholder="Search by name, email, or ID..."
              @input="handleFilterChange"
            />

            <Select
              v-model="accountFilters.account_type"
              label="Account Type"
              :options="accountTypeOptions"
              placeholder="All Types"
              @change="handleFilterChange"
            />

            <Select
              v-model="accountFilters.status"
              label="Status"
              :options="statusOptions"
              placeholder="All Statuses"
              @change="handleFilterChange"
            />

            <Input
              v-model="accountFilters.department"
              label="Department"
              placeholder="Filter by department..."
              @input="handleFilterChange"
            />
          </div>

          <div class="flex justify-end mt-4">
            <Button @click="clearFilters" variant="outline" size="sm"> Clear Filters </Button>
          </div>
        </div>
      </Card>

      <!-- Accounts Table -->
      <Card>
        <DataTable
          :columns="accountColumns"
          :data="formattedAccounts"
          :loading="accountsLoading"
          :actions="accountActions"
        />
      </Card>
    </div>

    <!-- Roles Tab Content -->
    <div v-if="activeTab === 'roles'" class="space-y-6">
      <!-- Roles Header -->
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-lg font-medium text-gray-900">Role Management</h2>
          <p class="text-sm text-gray-600">Manage user roles and permissions</p>
        </div>
        <Button @click="showCreateRoleModal = true"> Create Role </Button>
      </div>

      <!-- Roles Table -->
      <Card>
        <DataTable
          :columns="roleColumns"
          :data="roles"
          :loading="rolesLoading"
          :actions="roleActions"
        />
      </Card>
    </div>

    <!-- Assign Account to User Modal -->
    <Modal
      :is-open="showAssignAccountModal"
      title="Assign Account to User"
      size="lg"
      @close="closeAssignAccountModal"
    >
      <div class="max-h-[70vh] overflow-y-auto">
        <form @submit.prevent="handleAssignAccountSubmit" class="space-y-6">
          <!-- Success Message -->
          <div
            v-if="assignAccountSuccess"
            class="p-3 bg-green-50 border border-green-200 rounded-lg"
          >
            <p class="text-green-600 text-sm">{{ assignAccountSuccess }}</p>
          </div>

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

    <!-- Edit Account Modal -->
    <Modal
      :is-open="showEditAccountModal"
      title="Edit Account"
      size="lg"
      @close="closeEditAccountModal"
    >
      <div class="max-h-[70vh] overflow-y-auto">
        <form @submit.prevent="handleEditAccountSubmit" class="space-y-6">
          <!-- General Errors -->
          <div
            v-if="editAccountErrors.general"
            class="p-3 bg-red-50 border border-red-200 rounded-lg"
          >
            <p class="text-red-600 text-sm">{{ editAccountErrors.general }}</p>
          </div>

          <!-- Account Information -->
          <div class="space-y-4">
            <h4 class="text-lg font-medium text-gray-900">Account Information</h4>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Select
                v-model="editAccountForm.account_type"
                label="Account Type"
                :options="accountTypeOptions"
                placeholder="Select Account Type"
                :error="editAccountErrors.account_type"
                required
              />

              <Input
                v-model="editAccountForm.department"
                label="Department"
                placeholder="Enter department (optional)"
                :error="editAccountErrors.department"
              />
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input
                v-model="editAccountForm.student_id"
                label="Student ID"
                placeholder="Enter student ID (if applicable)"
                :error="editAccountErrors.student_id"
              />

              <Input
                v-model="editAccountForm.employee_id"
                label="Employee ID"
                placeholder="Enter employee ID (if applicable)"
                :error="editAccountErrors.employee_id"
              />
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Select
                v-model="editAccountForm.status"
                label="Status"
                :options="statusOptions"
                placeholder="Select Status"
                :error="editAccountErrors.status"
                required
              />
            </div>
          </div>

          <!-- Action Buttons -->
          <div class="flex justify-end space-x-3 pt-6 border-t border-gray-200">
            <Button
              type="button"
              variant="secondary"
              @click="closeEditAccountModal"
              :disabled="editAccountSubmitting"
            >
              Cancel
            </Button>
            <Button
              type="submit"
              :loading="editAccountSubmitting"
              loading-text="Updating Account..."
            >
              Update Account
            </Button>
          </div>
        </form>
      </div>
    </Modal>

    <!-- Create/Edit Role Modal -->
    <Modal
      :is-open="showCreateRoleModal || !!editingRole"
      :title="editingRole ? 'Edit Role' : 'Create Role'"
      size="lg"
      @close="closeRoleModal"
    >
      <form @submit.prevent="handleRoleSubmit" class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="roleFormData.name"
            label="Role Name"
            placeholder="e.g., Admissions Officer, Finance Manager"
            :error="roleErrors.name"
            required
          />

          <Select
            v-model="roleFormData.university_id"
            label="University Branch"
            :options="universityOptions"
            placeholder="Select University Branch"
            :error="roleErrors.university_id"
            required
          />
        </div>

        <Textarea
          v-model="roleFormData.description"
          label="Description"
          placeholder="Describe the role's responsibilities and scope"
          :error="roleErrors.description"
        />

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">Permissions</label>
          <div
            class="grid grid-cols-2 md:grid-cols-3 gap-2 max-h-40 overflow-y-auto border border-gray-200 rounded-lg p-3"
          >
            <label
              v-for="permission in permissions"
              :key="permission.id"
              class="flex items-center space-x-2 text-sm"
            >
              <input
                type="checkbox"
                :value="permission.id"
                v-model="selectedPermissions"
                class="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"
              />
              <span class="text-gray-700">{{ permission.name }}</span>
            </label>
          </div>
        </div>

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeRoleModal"> Cancel </Button>
          <Button type="submit" :loading="roleSubmitting">
            {{ editingRole ? 'Update' : 'Create' }} Role
          </Button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, watch } from 'vue'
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
  name: 'AccountsAndRoles',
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
    // Tab state
    const activeTab = ref('accounts')

    // Accounts data
    const accounts = ref([])
    const accountsLoading = ref(true)

    // Roles data
    const roles = ref([])
    const rolesLoading = ref(true)
    const permissions = ref([])
    const universityOptions = ref([])

    // Users data for assign account
    const users = ref([])

    // Account filters
    const accountFilters = reactive({
      search: '',
      account_type: 'staff', // Default to staff
      status: 'active',
      department: ''
    })

    // Assign Account Modal State
    const showAssignAccountModal = ref(false)
    const assignAccountSubmitting = ref(false)
    const assignAccountSuccess = ref('')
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

    // Edit Account Modal State
    const showEditAccountModal = ref(false)
    const editingAccount = ref(null)
    const editAccountSubmitting = ref(false)
    const editAccountForm = reactive({
      account_type: '',
      department: '',
      student_id: '',
      employee_id: '',
      status: ''
    })
    const editAccountErrors = ref({})

    // Role Modal State
    const showCreateRoleModal = ref(false)
    const editingRole = ref(null)
    const roleSubmitting = ref(false)
    const selectedPermissions = ref([])
    const roleFormData = reactive({
      name: '',
      university_id: '',
      description: '',
      is_active: true
    })
    const roleErrors = ref({})

    // Data table columns
    const accountColumns = [
      { key: 'user_full_name', header: 'User Name', sortable: true },
      { key: 'user_email', header: 'Email', sortable: true },
      { key: 'account_type', header: 'Account Type', sortable: true },
      { key: 'university_name', header: 'University', sortable: true },
      { key: 'department', header: 'Department', sortable: true },
      { key: 'status', header: 'Status', sortable: true }
    ]

    const roleColumns = [
      { key: 'name', header: 'Role Name', sortable: true },
      { key: 'description', header: 'Description', sortable: true },
      { key: 'university_name', header: 'University', sortable: true },
      { key: 'permissions_count', header: 'Permissions', sortable: true },
      { key: 'is_active', header: 'Status', sortable: true }
    ]

    // Data table actions
    const accountActions = row => {
      return `
        <button 
          onclick="window.editAccount('${row.id}')" 
          class="text-indigo-600 hover:text-indigo-900 font-medium"
        >
          Edit
        </button>
      `
    }

    const roleActions = row => {
      return `
        <div class="flex space-x-2">
          <button 
            onclick="window.editRole('${row.id}')" 
            class="text-indigo-600 hover:text-indigo-900 font-medium"
          >
            Edit
          </button>
          <button 
            onclick="window.deleteRole('${row.id}')" 
            class="text-red-600 hover:text-red-900 font-medium"
          >
            Delete
          </button>
        </div>
      `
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

    // Format accounts data to include user names
    const formattedAccounts = computed(() => {
      return accounts.value.map(account => ({
        ...account,
        user_full_name: account.user
          ? `${account.user.first_name} ${account.user.last_name}`.trim()
          : 'N/A',
        user_email: account.user ? account.user.email : 'N/A',
        university_name: account.university ? account.university.name : 'N/A'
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

    const statusOptions = [
      { value: 'active', label: 'Active' },
      { value: 'inactive', label: 'Inactive' },
      { value: 'suspended', label: 'Suspended' },
      { value: 'pending', label: 'Pending' }
    ]

    // Fetch functions
    const fetchAccounts = async () => {
      accountsLoading.value = true
      try {
        // Get the current user's active account to determine the university
        const currentUserResponse = await api.get('/auth/current-user/')
        const currentUser = currentUserResponse.data

        let universityId = null
        if (currentUser.active_account && currentUser.active_account.university) {
          // Extract the ID from the university object
          universityId =
            typeof currentUser.active_account.university === 'object'
              ? currentUser.active_account.university.id
              : currentUser.active_account.university
        }

        console.log('Fetching accounts for university:', universityId)
        console.log('University object:', currentUser.active_account?.university)

        // Build query parameters for search-accounts endpoint
        const params = new URLSearchParams()
        if (universityId) {
          params.append('university_id', universityId)
        }
        if (accountFilters.account_type) {
          params.append('account_type', accountFilters.account_type)
        }
        if (accountFilters.status) {
          params.append('status', accountFilters.status)
        }
        if (accountFilters.department) {
          params.append('department', accountFilters.department)
        }
        if (accountFilters.search) {
          params.append('search', accountFilters.search)
        }

        // Use search-accounts endpoint
        const response = await api.get(`/auth/search-accounts/?${params.toString()}`)
        accounts.value = response.data.results || []
        console.log('Search accounts endpoint response:', response.data)
        console.log('University accounts fetched:', accounts.value)
      } catch (error) {
        console.error('Error fetching accounts:', error)
        accounts.value = []
      } finally {
        accountsLoading.value = false
      }
    }

    const fetchRoles = async () => {
      rolesLoading.value = true
      try {
        const response = await api.get('/roles/')
        roles.value = response.data.results || response.data
        console.log('Roles fetched:', roles.value)
      } catch (error) {
        console.error('Error fetching roles:', error)
      } finally {
        rolesLoading.value = false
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
        universityOptions.value = universities.map(university => ({
          value: university.id,
          label: university.name
        }))
        console.log('Universities fetched and formatted:', universityOptions.value)
      } catch (error) {
        console.error('Error fetching universities:', error)
      }
    }

    const fetchUsers = async () => {
      try {
        const response = await api.get('/users/')
        users.value = response.data.results || response.data
        console.log('Users fetched:', users.value)
      } catch (error) {
        console.error('Error fetching users:', error)
      }
    }

    // Filter functions
    const handleFilterChange = () => {
      // Debounce search input
      if (accountFilters.search) {
        clearTimeout(searchTimeout.value)
        searchTimeout.value = setTimeout(() => {
          fetchAccounts()
        }, 500)
      } else {
        fetchAccounts()
      }
    }

    const clearFilters = () => {
      accountFilters.search = ''
      accountFilters.account_type = 'staff' // Reset to default
      accountFilters.status = 'active'
      accountFilters.department = ''
      fetchAccounts()
    }

    // Search timeout for debouncing
    const searchTimeout = ref(null)

    // Action handlers
    const handleAccountAction = (action, row) => {
      console.log('Account action:', action, row)
      if (action === 'edit') {
        editAccount(row.id)
      }
    }

    const handleRoleAction = (action, row) => {
      console.log('Role action:', action, row)
      if (action === 'edit') {
        editRole(row.id)
      } else if (action === 'delete') {
        deleteRole(row.id)
      }
    }

    // Assign Account Functions
    const handleAssignAccountButtonClick = async () => {
      console.log('Assign Account button clicked')
      showAssignAccountModal.value = true

      // Fetch required data when opening the modal
      try {
        await Promise.all([fetchUsers(), fetchRoles(), fetchUniversities()])
        console.log('Data fetched for assign account modal')
      } catch (error) {
        console.error('Error fetching data for assign account modal:', error)
      }
    }

    const handleAssignAccountSubmit = async () => {
      assignAccountSubmitting.value = true
      Object.keys(assignAccountErrors.value).forEach(key => delete assignAccountErrors.value[key])

      try {
        // Extract user_id from array if it's an array (from MultiSelect)
        const userId = Array.isArray(assignAccountForm.user_id)
          ? assignAccountForm.user_id[0]
          : assignAccountForm.user_id

        // Validate required fields
        if (!userId) {
          assignAccountErrors.value.user_id = ['User is required']
          assignAccountSubmitting.value = false
          return
        }
        if (!assignAccountForm.role_id) {
          assignAccountErrors.value.role_id = ['Role is required']
          assignAccountSubmitting.value = false
          return
        }
        if (!assignAccountForm.university_id) {
          assignAccountErrors.value.university_id = ['University is required']
          assignAccountSubmitting.value = false
          return
        }
        if (!assignAccountForm.account_type) {
          assignAccountErrors.value.account_type = ['Account type is required']
          assignAccountSubmitting.value = false
          return
        }

        const formData = {
          user_id: userId,
          role_id: assignAccountForm.role_id,
          university_id: assignAccountForm.university_id,
          account_type: assignAccountForm.account_type,
          department: assignAccountForm.department || '',
          student_id: assignAccountForm.student_id || null,
          employee_id: assignAccountForm.employee_id || null
        }

        console.log('Submitting assign account form data:', formData)
        console.log('Form validation - user_id:', formData.user_id)
        console.log('Form validation - role_id:', formData.role_id)
        console.log('Form validation - university_id:', formData.university_id)
        console.log('Form validation - account_type:', formData.account_type)

        const response = await api.post('/auth/assign-account-to-user/', formData)

        if (response.status === 201 || response.status === 200) {
          // Set success message
          assignAccountSuccess.value = response.data.message || 'Account assigned successfully!'

          // Clear form and close modal after a short delay
          setTimeout(() => {
            closeAssignAccountModal()
            fetchAccounts() // Refresh accounts list
          }, 1500)

          console.log('Account assigned/updated successfully:', response.data)
        }
      } catch (error) {
        console.error('Error assigning account:', error)
        console.error('Error response data:', error.response?.data)
        console.error('Error response status:', error.response?.status)
        console.error('Error response headers:', error.response?.headers)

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
      assignAccountSuccess.value = ''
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

    // Edit Account Functions
    const editAccount = id => {
      const account = accounts.value.find(a => a.id === id)
      if (account) {
        console.log('Editing account:', account)
        console.log('Account user:', account.user)
        console.log('Account university:', account.university)

        editingAccount.value = account
        editAccountForm.account_type = account.account_type || ''
        editAccountForm.department = account.department || ''
        editAccountForm.student_id = account.student_id || ''
        editAccountForm.employee_id = account.employee_id || ''
        editAccountForm.status = account.status || 'active'
        showEditAccountModal.value = true
      }
    }

    const handleEditAccountSubmit = async () => {
      editAccountSubmitting.value = true
      Object.keys(editAccountErrors.value).forEach(key => delete editAccountErrors.value[key])

      try {
        // Include required fields that the backend expects
        const formData = {
          ...editAccountForm,
          user_id: editingAccount.value.user?.id || editingAccount.value.user,
          university_id: editingAccount.value.university?.id || editingAccount.value.university
        }

        console.log('Submitting edit account form data:', formData)
        console.log('Editing account:', editingAccount.value)

        const response = await api.put(`/accounts/${editingAccount.value.id}/`, formData)

        if (response.status === 200) {
          closeEditAccountModal()
          fetchAccounts() // Refresh accounts list
          console.log('Account updated successfully:', response.data)
        }
      } catch (error) {
        console.error('Error updating account:', error)
        console.error('Error response data:', error.response?.data)
        console.error('Error response status:', error.response?.status)

        if (error.response?.data) {
          Object.assign(editAccountErrors.value, error.response.data)
        } else {
          editAccountErrors.value.general = 'Failed to update account. Please try again.'
        }
      } finally {
        editAccountSubmitting.value = false
      }
    }

    const closeEditAccountModal = () => {
      showEditAccountModal.value = false
      editingAccount.value = null
      Object.keys(editAccountForm).forEach(key => {
        if (key === 'status') {
          editAccountForm[key] = 'active'
        } else {
          editAccountForm[key] = ''
        }
      })
      Object.keys(editAccountErrors.value).forEach(key => delete editAccountErrors.value[key])
    }

    // Role Functions
    const handleRoleSubmit = async () => {
      roleSubmitting.value = true
      Object.keys(roleErrors.value).forEach(key => delete roleErrors.value[key])

      try {
        const url = editingRole.value ? `/roles/${editingRole.value.id}/` : '/roles/'
        const method = editingRole.value ? 'PUT' : 'POST'

        const data = {
          ...roleFormData,
          permissions: selectedPermissions.value
        }

        const response = await api({
          method,
          url,
          data
        })

        if (response.status === 200 || response.status === 201) {
          closeRoleModal()
          fetchRoles()
        }
      } catch (error) {
        if (error.response?.data) {
          Object.assign(roleErrors.value, error.response.data)
        }
      } finally {
        roleSubmitting.value = false
      }
    }

    const closeRoleModal = () => {
      showCreateRoleModal.value = false
      editingRole.value = null
      selectedPermissions.value = []
      Object.keys(roleFormData).forEach(key => {
        if (key === 'is_active') {
          roleFormData[key] = true
        } else {
          roleFormData[key] = ''
        }
      })
      Object.keys(roleErrors.value).forEach(key => delete roleErrors.value[key])
    }

    const editRole = id => {
      const role = roles.value.find(r => r.id === id)
      if (role) {
        editingRole.value = role
        Object.assign(roleFormData, role)
        selectedPermissions.value = role.permissions?.map(p => p.id) || []
        showCreateRoleModal.value = true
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

    // Make functions available globally for inline onclick handlers
    window.editAccount = editAccount
    window.editRole = editRole
    window.deleteRole = deleteRole

    onMounted(() => {
      fetchAccounts()
      fetchRoles()
      fetchPermissions()
      fetchUniversities()
      fetchUsers()
    })

    // Watch for filter changes
    watch(
      () => accountFilters.account_type,
      () => {
        fetchAccounts()
      }
    )

    watch(
      () => accountFilters.status,
      () => {
        fetchAccounts()
      }
    )

    watch(
      () => accountFilters.department,
      () => {
        fetchAccounts()
      }
    )

    return {
      // Tab state
      activeTab,

      // Accounts
      accounts,
      formattedAccounts,
      accountsLoading,
      accountColumns,
      accountActions,
      accountFilters,
      handleFilterChange,
      clearFilters,
      handleAccountAction,

      // Roles
      roles,
      rolesLoading,
      roleColumns,
      roleActions,
      handleRoleAction,

      // Assign Account Modal
      showAssignAccountModal,
      assignAccountSubmitting,
      assignAccountSuccess,
      assignAccountForm,
      assignAccountErrors,
      userOptions,
      roleOptions,
      accountTypeOptions,
      statusOptions,
      universityOptions,
      handleAssignAccountButtonClick,
      handleAssignAccountSubmit,
      closeAssignAccountModal,

      // Edit Account Modal
      showEditAccountModal,
      editingAccount,
      editAccountSubmitting,
      editAccountForm,
      editAccountErrors,
      editAccount,
      handleEditAccountSubmit,
      closeEditAccountModal,

      // Role Modal
      showCreateRoleModal,
      editingRole,
      roleSubmitting,
      roleFormData,
      roleErrors,
      selectedPermissions,
      permissions,
      handleRoleSubmit,
      closeRoleModal
    }
  }
}
</script>
