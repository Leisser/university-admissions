<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Permission Management</h1>
        <p class="text-gray-600">Manage system permissions and access controls</p>
      </div>
      <div class="flex space-x-3">
        <Button variant="secondary" @click="handleAssignButtonClick"> Assign Permissions </Button>
        <Button @click="showCreateModal = true"> Create Permission </Button>
      </div>
    </div>

    <!-- Permissions Table -->
    <Card>
      <DataTable :columns="columns" :data="permissions" :loading="loading" :actions="actions" />
    </Card>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingPermission"
      :title="editingPermission ? 'Edit Permission' : 'Create Permission'"
      @close="closeModal"
    >
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.name"
            label="Permission Name"
            placeholder="e.g., view_applications, edit_universities"
            :error="errors.name"
            required
          />

          <Input
            v-model="formData.codename"
            label="Code Name"
            placeholder="e.g., view_applications"
            :error="errors.codename"
            required
          />
        </div>

        <Textarea
          v-model="formData.description"
          label="Description"
          placeholder="Enter permission description"
          :error="errors.description"
        />

        <div class="flex items-center">
          <input
            v-model="formData.is_active"
            type="checkbox"
            id="is_active"
            class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label for="is_active" class="ml-2 block text-sm text-gray-900">
            Active Permission
          </label>
        </div>

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeModal"> Cancel </Button>
          <Button type="submit" :loading="submitting">
            {{ editingPermission ? 'Update' : 'Create' }} Permission
          </Button>
        </div>
      </form>
    </Modal>

    <!-- Assign Permissions Modal -->
    <Modal
      :is-open="showAssignModal"
      title="Assign Permissions to Account"
      @close="closeAssignModal"
      size="xl"
    >
      <div v-if="showAssignModal" class="py-4">
        <form @submit.prevent="handleAssignSubmit" class="space-y-6">
          <!-- Account Selection -->
          <div>
            <MultiSelect
              v-model="assignForm.selectedAccount"
              :options="accountOptions"
              label="Select Account"
              placeholder="Search and select an account to assign permissions to..."
              :error="assignErrors.account"
              required
              searchable
              :single-select="true"
            />
          </div>

          <!-- Permission Selection -->
          <div>
            <MultiSelect
              v-model="assignForm.selectedPermissions"
              :options="permissionOptions"
              label="Select Permissions"
              placeholder="Search and select permissions..."
              :error="assignErrors.permissions"
              required
              searchable
            />
            <p class="text-sm text-gray-500 mt-1">
              Selected {{ assignForm.selectedPermissions.length }} permission(s)
            </p>
          </div>

          <!-- Expiration Date -->
          <div>
            <Input
              v-model="assignForm.expires_at"
              label="Expiration Date (Optional)"
              type="datetime-local"
              :error="assignErrors.expires_at"
            />
            <p class="text-sm text-gray-500 mt-1">Leave empty for permanent assignment</p>
          </div>

          <!-- Reason -->
          <div>
            <Input
              v-model="assignForm.reason"
              label="Reason for Assignment"
              placeholder="Why are these permissions being assigned?"
              type="textarea"
              :error="assignErrors.reason"
            />
          </div>

          <!-- Current Account Permissions Preview -->
          <div v-if="selectedAccountPermissions.length > 0" class="border-t pt-4">
            <h4 class="text-md font-medium text-gray-900 mb-3">
              Current Permissions for {{ getSelectedAccountName() }}
            </h4>
            <div class="max-h-40 overflow-y-auto space-y-2">
              <div
                v-for="permission in selectedAccountPermissions"
                :key="permission.id"
                class="flex items-center justify-between p-2 border border-gray-200 rounded text-sm"
              >
                <div class="flex items-center space-x-2">
                  <span class="font-medium">{{ permission.name }}</span>
                  <span class="text-gray-500">({{ permission.code }})</span>
                </div>
                <span
                  :class="
                    permission.source === 'direct'
                      ? 'bg-green-100 text-green-800'
                      : 'bg-blue-100 text-blue-800'
                  "
                  class="inline-flex px-2 py-1 text-xs font-semibold rounded-full"
                >
                  {{ permission.source }}
                </span>
              </div>
            </div>
          </div>

          <!-- Error Display -->
          <div v-if="assignErrors.general" class="p-4 bg-red-50 border border-red-200 rounded-lg">
            <p class="text-red-600 text-sm">{{ assignErrors.general }}</p>
          </div>

          <!-- Success Message -->
          <div v-if="assignSuccess" class="p-4 bg-green-50 border border-green-200 rounded-lg">
            <p class="text-green-600 text-sm">{{ assignSuccess }}</p>
          </div>

          <!-- Action Buttons -->
          <div class="flex justify-end space-x-3 pt-4 border-t border-gray-200">
            <Button variant="secondary" @click="closeAssignModal"> Cancel </Button>
            <Button type="submit" :loading="assignSubmitting"> Assign Permissions </Button>
          </div>
        </form>
      </div>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Textarea from '@/components/ui/Textarea.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import MultiSelect from '@/components/ui/MultiSelect.vue'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'

export default {
  name: 'Permissions',
  components: {
    Card,
    Button,
    Input,
    Textarea,
    Modal,
    DataTable,
    MultiSelect
  },
  setup() {
    const authStore = useAuthStore()
    const permissions = ref([])
    const loading = ref(true)
    const showCreateModal = ref(false)
    const showAssignModal = ref(false)
    const editingPermission = ref(null)
    const submitting = ref(false)
    const assignSubmitting = ref(false)
    const assignSuccess = ref('')
    const selectedAccountPermissions = ref([])
    const accounts = ref([])
    const roles = ref([])

    const formData = reactive({
      name: '',
      codename: '',
      description: '',
      is_active: true
    })

    const assignForm = reactive({
      selectedAccount: [],
      selectedPermissions: [],
      expires_at: '',
      reason: ''
    })

    const errors = reactive({})
    const assignErrors = reactive({})

    // Computed properties for dropdowns
    const accountOptions = computed(() => {
      console.log('Computing accountOptions, accounts.value:', accounts.value)

      // Ensure accounts.value is an array
      if (!Array.isArray(accounts.value)) {
        console.warn('accounts.value is not an array:', accounts.value)
        return []
      }

      const options = accounts.value.map(account => {
        const fullName = `${account.user?.first_name || ''} ${account.user?.last_name || ''}`.trim()
        const email = account.user?.email || ''
        const university = account.university?.name || 'No University'
        const accountType = account.account_type || 'Unknown'

        return {
          value: account.id,
          label: fullName ? `${fullName} (${email})` : email,
          description: `${university} - ${accountType}`,
          searchText: `${fullName} ${email} ${university} ${accountType}`.toLowerCase()
        }
      })
      console.log('Account options computed:', options)
      return options
    })

    const permissionOptions = computed(() => {
      if (!Array.isArray(permissions.value)) {
        return []
      }
      return permissions.value.map(permission => ({
        value: permission.code,
        label: `${permission.name} (${permission.code})`,
        description: permission.description || permission.module
      }))
    })

    const columns = [
      {
        key: 'name',
        header: 'Permission Name'
      },
      {
        key: 'codename',
        header: 'Code Name'
      },
      {
        key: 'description',
        header: 'Description'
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

    const actions = permission => `
      <div class="flex space-x-2">
        <button
          onclick="editPermission('${permission.id}')"
          class="text-primary-600 hover:text-primary-900"
        >
          Edit
        </button>
        <button
          onclick="deletePermission('${permission.id}')"
          class="text-red-600 hover:text-red-900"
        >
          Delete
        </button>
      </div>
    `

    const fetchPermissions = async () => {
      loading.value = true
      try {
        const response = await api.get('/permissions/')
        permissions.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching permissions:', error)
      } finally {
        loading.value = false
      }
    }

    const fetchAccounts = async () => {
      try {
        console.log('Fetching all accounts...')
        console.log('Auth store state:', {
          isAuthenticated: authStore.isAuthenticated,
          user: authStore.user,
          activeAccount: authStore.activeAccount,
          token: authStore.token
        })
        console.log('Current user:', authStore.user)
        console.log('Is superuser:', authStore.user?.is_superuser)
        console.log('Active account:', authStore.activeAccount)
        console.log('User permissions:', authStore.activeAccount?.permissions)

        // Check if user is authenticated
        if (!authStore.isAuthenticated) {
          console.warn('User is not authenticated, cannot fetch accounts')
          accounts.value = []
          return
        }

        // Try the new search accounts endpoint first
        let response
        try {
          response = await api.get('/auth/search-accounts/')
          console.log('Search accounts endpoint response:', response.data)
        } catch (searchError) {
          console.log(
            'Search accounts endpoint failed, trying general accounts:',
            searchError.response?.status
          )
          // Fallback to general accounts endpoint
          try {
            response = await api.get('/accounts/')
            console.log('General accounts endpoint response:', response.data)
          } catch (generalError) {
            console.log(
              'General accounts endpoint failed, trying user-accounts:',
              generalError.response?.status
            )
            // Final fallback to user-accounts endpoint
            response = await api.get('/auth/user-accounts/')
            console.log('User accounts endpoint response:', response.data)
          }
        }

        console.log('Raw API response:', response.data)
        console.log('Response status:', response.status)
        console.log('Response headers:', response.headers)

        // Handle different response formats
        if (response.data.results && Array.isArray(response.data.results)) {
          accounts.value = response.data.results
        } else if (Array.isArray(response.data)) {
          accounts.value = response.data
        } else if (response.data.accounts && Array.isArray(response.data.accounts)) {
          accounts.value = response.data.accounts
        } else {
          console.warn('Unexpected accounts data format:', response.data)
          accounts.value = []
        }

        console.log('All accounts fetched:', accounts.value.length, accounts.value)
      } catch (error) {
        console.error('Error fetching accounts:', error)
        console.error('Error details:', {
          status: error.response?.status,
          statusText: error.response?.statusText,
          data: error.response?.data,
          message: error.message
        })
        accounts.value = []
      }
    }

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        const url = editingPermission.value
          ? `/permissions/${editingPermission.value.id}/`
          : '/permissions/'
        const method = editingPermission.value ? 'PUT' : 'POST'

        const response = await api({
          method,
          url,
          data: formData
        })

        if (response.status === 200 || response.status === 201) {
          closeModal()
          fetchPermissions()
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
      editingPermission.value = null
      Object.keys(formData).forEach(key => {
        if (key === 'is_active') {
          formData[key] = true
        } else {
          formData[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editPermission = id => {
      const permission = permissions.value.find(p => p.id === id)
      if (permission) {
        editingPermission.value = permission
        Object.assign(formData, permission)
        showCreateModal.value = true
      }
    }

    const deletePermission = async id => {
      if (confirm('Are you sure you want to delete this permission?')) {
        try {
          await api.delete(`/permissions/${id}/`)
          fetchPermissions()
        } catch (error) {
          console.error('Error deleting permission:', error)
        }
      }
    }

    const handleAssignSubmit = async () => {
      assignSubmitting.value = true
      assignSuccess.value = ''
      Object.keys(assignErrors).forEach(key => delete assignErrors[key])

      try {
        if (assignForm.selectedAccount.length === 0) {
          assignErrors.account = 'Please select an account'
          return
        }

        if (assignForm.selectedPermissions.length === 0) {
          assignErrors.permissions = 'Please select at least one permission'
          return
        }

        // Assign each permission directly to the account
        const accountId = assignForm.selectedAccount[0]
        const permissionCodes = assignForm.selectedPermissions
        let successCount = 0
        let errorCount = 0

        for (const permissionCode of permissionCodes) {
          try {
            const response = await api.post('/auth/assign-permission/', {
              account_id: accountId,
              permission_code: permissionCode,
              expires_at: assignForm.expires_at || null,
              reason: assignForm.reason
            })

            if (response.data.success) {
              successCount++
            } else {
              errorCount++
            }
          } catch (error) {
            console.error(`Error assigning permission ${permissionCode}:`, error)
            errorCount++
          }
        }

        // Update the account permissions display
        await loadAccountPermissions()

        if (successCount > 0) {
          assignSuccess.value = `Successfully assigned ${successCount} permission(s)${errorCount > 0 ? ` (${errorCount} failed)` : ''}`

          // Clear form after successful assignment
          setTimeout(() => {
            closeAssignModal()
          }, 2000)
        } else {
          assignErrors.general = 'Failed to assign any permissions. Please try again.'
        }
      } catch (error) {
        console.error('Error assigning permissions:', error)
        assignErrors.general = 'Failed to assign permissions. Please try again.'
      } finally {
        assignSubmitting.value = false
      }
    }

    const handleAssignButtonClick = () => {
      console.log('Assign Permissions button clicked')
      console.log('Current showAssignModal value:', showAssignModal.value)
      console.log('Auth store state:', {
        isAuthenticated: authStore.isAuthenticated,
        user: authStore.user,
        activeAccount: authStore.activeAccount
      })
      showAssignModal.value = true
      console.log('After setting showAssignModal to true:', showAssignModal.value)

      // Fetch accounts when opening the modal
      fetchAccounts()
    }

    const closeAssignModal = () => {
      showAssignModal.value = false
      assignForm.selectedAccount = []
      assignForm.selectedPermissions = []
      assignForm.expires_at = ''
      assignForm.reason = ''
      assignSuccess.value = ''
      selectedAccountPermissions.value = []
      Object.keys(assignErrors).forEach(key => delete assignErrors[key])
    }

    const loadAccountPermissions = async () => {
      if (!assignForm.selectedAccount || assignForm.selectedAccount.length === 0) {
        selectedAccountPermissions.value = []
        return
      }

      try {
        const accountId = assignForm.selectedAccount[0]
        const response = await api.get(`/auth/account-permissions/${accountId}/`)
        if (response.data.success) {
          selectedAccountPermissions.value = response.data.permissions || []
        }
      } catch (error) {
        console.error('Error loading account permissions:', error)
        selectedAccountPermissions.value = []
      }
    }

    // Watch for account selection changes
    watch(
      () => assignForm.selectedAccount,
      newAccountSelection => {
        if (newAccountSelection && newAccountSelection.length > 0) {
          loadAccountPermissions()
        } else {
          selectedAccountPermissions.value = []
        }
      }
    )

    const getSelectedAccountName = () => {
      if (!assignForm.selectedAccount || assignForm.selectedAccount.length === 0) {
        return 'Selected Account'
      }

      const accountId = assignForm.selectedAccount[0]
      const account = accounts.value.find(acc => acc.id === accountId)

      if (account) {
        const fullName = `${account.user?.first_name || ''} ${account.user?.last_name || ''}`.trim()
        const email = account.user?.email || ''
        return fullName ? `${fullName} (${email})` : email
      }

      return 'Selected Account'
    }

    // Make functions available globally for inline onclick handlers
    window.editPermission = editPermission
    window.deletePermission = deletePermission

    onMounted(() => {
      fetchPermissions()
      fetchAccounts()
    })

    return {
      authStore,
      permissions,
      loading,
      showCreateModal,
      showAssignModal,
      editingPermission,
      submitting,
      assignSubmitting,
      assignSuccess,
      selectedAccountPermissions,
      accounts,
      roles,
      formData,
      assignForm,
      errors,
      assignErrors,
      accountOptions,
      permissionOptions,
      columns,
      actions,
      handleSubmit,
      handleAssignSubmit,
      handleAssignButtonClick,
      closeModal,
      closeAssignModal,
      loadAccountPermissions,
      getSelectedAccountName
    }
  }
}
</script>
