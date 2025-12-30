<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div>
      <h1 class="text-2xl font-bold text-gray-900">Account Management</h1>
      <p class="text-gray-600">Manage your accounts and merge multiple accounts</p>
    </div>

    <!-- Current Account Info -->
    <Card>
      <div class="px-6 py-4 border-b border-gray-200">
        <h3 class="text-lg font-medium text-gray-900">Current Account</h3>
      </div>
      <div class="p-6">
        <div v-if="activeAccount" class="flex items-center space-x-4">
          <div class="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center">
            <span class="text-primary-600 text-lg font-medium">
              {{ activeAccount.university?.name?.charAt(0) || 'U' }}
            </span>
          </div>
          <div>
            <h4 class="text-lg font-medium text-gray-900">{{ activeAccount.university?.name }}</h4>
            <p class="text-sm text-gray-600">{{ activeAccount.role?.name }}</p>
            <p class="text-xs text-gray-500">Account ID: {{ activeAccount.id }}</p>
          </div>
        </div>
        <div v-else class="text-gray-500">No active account</div>
      </div>
    </Card>

    <!-- Available Accounts -->
    <Card>
      <div class="px-6 py-4 border-b border-gray-200">
        <h3 class="text-lg font-medium text-gray-900">Available Accounts</h3>
      </div>
      <div class="p-6">
        <div v-if="accounts.length === 0" class="text-gray-500 text-center py-8">
          No additional accounts found
        </div>
        <div v-else class="space-y-4">
          <div
            v-for="account in accounts"
            :key="account.id"
            class="flex items-center justify-between p-4 border border-gray-200 rounded-lg"
          >
            <div class="flex items-center space-x-4">
              <div class="w-10 h-10 bg-gray-100 rounded-full flex items-center justify-center">
                <span class="text-gray-600 text-sm font-medium">
                  {{ account.university?.name?.charAt(0) || 'U' }}
                </span>
              </div>
              <div>
                <h4 class="font-medium text-gray-900">{{ account.university?.name }}</h4>
                <p class="text-sm text-gray-600">{{ account.role?.name }}</p>
              </div>
            </div>
            <Button
              v-if="account.id !== activeAccount?.id"
              @click="switchToAccount(account.id)"
              :loading="switchingAccount === account.id"
            >
              Switch to this account
            </Button>
            <span v-else class="text-sm text-primary-600 font-medium"> Current Account </span>
          </div>
        </div>
      </div>
    </Card>

    <!-- Account Merge Section -->
    <Card>
      <div class="px-6 py-4 border-b border-gray-200">
        <h3 class="text-lg font-medium text-gray-900">Merge Accounts</h3>
        <p class="text-sm text-gray-600 mt-1">Combine multiple accounts into one</p>
      </div>
      <div class="p-6">
        <div v-if="accounts.length < 2" class="text-gray-500 text-center py-8">
          You need at least 2 accounts to merge
        </div>
        <div v-else>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
            <Select
              v-model="mergeForm.primary_account_id"
              label="Primary Account (will be kept)"
              :options="accountOptions"
              placeholder="Select primary account"
              :error="mergeErrors.primary_account_id"
              required
            />
            <Select
              v-model="mergeForm.secondary_account_id"
              label="Secondary Account (will be merged)"
              :options="accountOptions"
              placeholder="Select secondary account"
              :error="mergeErrors.secondary_account_id"
              required
            />
          </div>

          <div class="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
            <div class="flex">
              <div class="flex-shrink-0">
                <svg class="h-5 w-5 text-yellow-400" viewBox="0 0 20 20" fill="currentColor">
                  <path
                    fill-rule="evenodd"
                    d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                    clip-rule="evenodd"
                  />
                </svg>
              </div>
              <div class="ml-3">
                <h3 class="text-sm font-medium text-yellow-800">
                  Important: Account Merge Warning
                </h3>
                <div class="mt-2 text-sm text-yellow-700">
                  <ul class="list-disc pl-5 space-y-1">
                    <li>The secondary account will be permanently deleted</li>
                    <li>
                      All data from the secondary account will be transferred to the primary account
                    </li>
                    <li>This action cannot be undone</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>

          <Button @click="initiateMerge" :loading="initiatingMerge" variant="warning">
            Initiate Account Merge
          </Button>
        </div>
      </div>
    </Card>

    <!-- Pending Merge Requests -->
    <Card v-if="pendingMerges.length > 0">
      <div class="px-6 py-4 border-b border-gray-200">
        <h3 class="text-lg font-medium text-gray-900">Pending Merge Requests</h3>
      </div>
      <div class="p-6">
        <div class="space-y-4">
          <div
            v-for="merge in pendingMerges"
            :key="merge.id"
            class="border border-gray-200 rounded-lg p-4"
          >
            <div class="flex items-center justify-between">
              <div>
                <h4 class="font-medium text-gray-900">
                  Merge {{ merge.secondary_account?.university?.name }} into
                  {{ merge.primary_account?.university?.name }}
                </h4>
                <p class="text-sm text-gray-600">Status: {{ merge.status }}</p>
                <p class="text-xs text-gray-500">
                  Created: {{ new Date(merge.created_at).toLocaleString() }}
                </p>
              </div>
              <div class="flex space-x-2">
                <Button
                  v-if="merge.status === 'pending_verification'"
                  @click="showVerifyModal(merge)"
                  size="sm"
                >
                  Verify
                </Button>
                <Button
                  v-if="merge.status === 'verified'"
                  @click="completeMerge(merge.id)"
                  :loading="completingMerge === merge.id"
                  variant="success"
                  size="sm"
                >
                  Complete Merge
                </Button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Card>

    <!-- Verification Modal -->
    <Modal :is-open="showVerifyModalFlag" title="Verify Account Merge" @close="closeVerifyModal">
      <div class="space-y-4">
        <div class="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <p class="text-sm text-blue-800">
            A verification token has been sent to your registered email/phone. Please enter the
            6-digit token to verify this merge request.
          </p>
        </div>

        <Input
          v-model="verifyToken"
          label="Verification Token"
          placeholder="Enter 6-digit token"
          maxlength="6"
          :error="verifyError"
          required
        />

        <div class="flex justify-end space-x-3">
          <Button variant="secondary" @click="closeVerifyModal"> Cancel </Button>
          <Button @click="verifyMergeToken" :loading="verifyingToken"> Verify Token </Button>
        </div>
      </div>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Modal from '@/components/ui/Modal.vue'

export default {
  name: 'AccountManagement',
  components: {
    Card,
    Button,
    Input,
    Select,
    Modal
  },
  setup() {
    const authStore = useAuthStore()

    const accounts = ref([])
    const activeAccount = ref(null)
    const pendingMerges = ref([])
    const switchingAccount = ref(null)
    const initiatingMerge = ref(false)
    const completingMerge = ref(null)
    const verifyingToken = ref(false)
    const showVerifyModalFlag = ref(false)
    const currentMergeRequest = ref(null)
    const verifyToken = ref('')
    const verifyError = ref('')

    const mergeForm = reactive({
      primary_account_id: '',
      secondary_account_id: ''
    })

    const mergeErrors = reactive({})

    const accountOptions = computed(() => {
      return accounts.value.map(account => ({
        value: account.id,
        label: `${account.university?.name} (${account.role?.name})`
      }))
    })

    const fetchAccounts = async () => {
      const result = await authStore.getUserAccounts()
      if (result.success) {
        accounts.value = result.data.accounts
        activeAccount.value = result.data.active_account
      }
    }

    const fetchPendingMerges = async () => {
      const result = await authStore.getMergeRequests()
      if (result.success) {
        pendingMerges.value = result.data.merge_requests || []
      }
    }

    const switchToAccount = async accountId => {
      switchingAccount.value = accountId
      try {
        const result = await authStore.switchAccount(accountId)
        if (result.success) {
          activeAccount.value = result.data.active_account
          // Refresh the page to update the UI
          window.location.reload()
        }
      } catch (error) {
        console.error('Error switching account:', error)
      } finally {
        switchingAccount.value = null
      }
    }

    const initiateMerge = async () => {
      if (!mergeForm.primary_account_id || !mergeForm.secondary_account_id) {
        return
      }

      if (mergeForm.primary_account_id === mergeForm.secondary_account_id) {
        mergeErrors.secondary_account_id = 'Primary and secondary accounts must be different'
        return
      }

      initiatingMerge.value = true
      Object.keys(mergeErrors).forEach(key => delete mergeErrors[key])

      try {
        const result = await authStore.initiateAccountMerge(
          mergeForm.primary_account_id,
          mergeForm.secondary_account_id
        )

        if (result.success) {
          // Reset form
          mergeForm.primary_account_id = ''
          mergeForm.secondary_account_id = ''
          // Refresh merge requests
          fetchPendingMerges()
        } else {
          mergeErrors.general = result.error
        }
      } catch (error) {
        mergeErrors.general = 'Failed to initiate merge'
      } finally {
        initiatingMerge.value = false
      }
    }

    const showVerifyModal = merge => {
      currentMergeRequest.value = merge
      showVerifyModalFlag.value = true
      verifyToken.value = ''
      verifyError.value = ''
    }

    const closeVerifyModal = () => {
      showVerifyModalFlag.value = false
      currentMergeRequest.value = null
      verifyToken.value = ''
      verifyError.value = ''
    }

    const verifyMergeToken = async () => {
      if (!verifyToken.value || verifyToken.value.length !== 6) {
        verifyError.value = 'Please enter a valid 6-digit token'
        return
      }

      verifyingToken.value = true
      verifyError.value = ''

      try {
        const result = await authStore.verifyMergeToken(
          verifyToken.value,
          currentMergeRequest.value.id
        )

        if (result.success) {
          closeVerifyModal()
          fetchPendingMerges()
        } else {
          verifyError.value = result.error
        }
      } catch (error) {
        verifyError.value = 'Failed to verify token'
      } finally {
        verifyingToken.value = false
      }
    }

    const completeMerge = async mergeRequestId => {
      if (!confirm('Are you sure you want to complete this merge? This action cannot be undone.')) {
        return
      }

      completingMerge.value = mergeRequestId

      try {
        const result = await authStore.completeAccountMerge(mergeRequestId)

        if (result.success) {
          // Refresh accounts and merges
          fetchAccounts()
          fetchPendingMerges()
        }
      } catch (error) {
        console.error('Error completing merge:', error)
      } finally {
        completingMerge.value = null
      }
    }

    onMounted(() => {
      fetchAccounts()
      fetchPendingMerges()
    })

    return {
      accounts,
      activeAccount,
      pendingMerges,
      switchingAccount,
      initiatingMerge,
      completingMerge,
      verifyingToken,
      showVerifyModalFlag,
      verifyToken,
      verifyError,
      mergeForm,
      mergeErrors,
      accountOptions,
      switchToAccount,
      initiateMerge,
      showVerifyModal,
      closeVerifyModal,
      verifyMergeToken,
      completeMerge
    }
  }
}
</script>
