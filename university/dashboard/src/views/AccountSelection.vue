<template>
  <div
    class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-cyan-50 flex items-center justify-center px-4 py-8"
  >
    <div class="max-w-4xl w-full">
      <!-- Header -->
      <div class="text-center mb-12">
        <div
          class="mx-auto h-24 w-24 flex items-center justify-center mb-8 bg-white rounded-full shadow-lg"
        >
          <img src="/logo.png" alt="UTAMU Logo" class="h-16 w-16 object-contain" />
        </div>
        <h1
          class="text-4xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent mb-4"
        >
          Select Your Account
        </h1>
        <p class="text-xl text-gray-600 max-w-2xl mx-auto leading-relaxed">
          Choose the account you want to use for this session. Your selection will determine your
          access level and permissions.
        </p>
      </div>

      <!-- Account Selection Card -->
      <div class="bg-white rounded-2xl shadow-xl border border-gray-100 overflow-hidden">
        <!-- Card Header -->
        <div class="bg-gradient-to-r from-indigo-500 to-purple-600 px-8 py-6">
          <div class="flex items-center space-x-3">
            <div
              class="w-10 h-10 bg-white bg-opacity-20 rounded-full flex items-center justify-center"
            >
              <svg class="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"
                />
              </svg>
            </div>
            <div>
              <h2 class="text-xl font-semibold text-white">Account Selection</h2>
              <p class="text-indigo-100 text-sm">{{ selectedUniversity?.name || 'University' }}</p>
            </div>
          </div>
        </div>

        <!-- Card Content -->
        <div class="p-8">
          <div v-if="loading" class="text-center py-12">
            <div
              class="inline-flex items-center justify-center w-16 h-16 bg-indigo-100 rounded-full mb-6"
            >
              <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
            </div>
            <h3 class="text-lg font-medium text-gray-900 mb-2">Loading Your Accounts</h3>
            <p class="text-gray-600">Please wait while we fetch your available accounts...</p>
          </div>

          <div v-else-if="accounts.length === 0 && !error" class="text-center py-12">
            <div
              class="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-6"
            >
              <svg
                class="w-8 h-8 text-gray-400"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"
                />
              </svg>
            </div>
            <h3 class="text-lg font-medium text-gray-900 mb-2">No Staff Accounts Found</h3>
            <p class="text-gray-600">
              You don't have any active staff accounts for
              {{ selectedUniversity?.name || 'this university' }}.
            </p>
          </div>

          <div v-else class="space-y-4">
            <div class="mb-6">
              <h3 class="text-lg font-semibold text-gray-900 mb-2">Available Staff Accounts</h3>
              <p class="text-gray-600">Select the account you want to use for this session</p>
            </div>

            <div class="grid gap-4">
              <div
                v-for="account in accounts"
                :key="account.id"
                class="relative group border-2 rounded-xl p-6 cursor-pointer transition-all duration-300 hover:shadow-lg hover:scale-[1.02]"
                :class="{
                  'border-indigo-500 bg-indigo-50 shadow-lg': selectedAccount?.id === account.id,
                  'border-gray-200 hover:border-indigo-300 hover:bg-gray-50':
                    selectedAccount?.id !== account.id
                }"
                @click="selectAccount(account)"
              >
                <!-- Selection Indicator -->
                <div class="absolute top-4 right-4">
                  <div
                    v-if="selectedAccount?.id === account.id"
                    class="w-6 h-6 bg-indigo-600 rounded-full flex items-center justify-center shadow-lg"
                  >
                    <svg
                      class="w-4 h-4 text-white"
                      fill="none"
                      viewBox="0 0 24 24"
                      stroke="currentColor"
                    >
                      <path
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        stroke-width="2"
                        d="M5 13l4 4L19 7"
                      />
                    </svg>
                  </div>
                  <div
                    v-else
                    class="w-6 h-6 border-2 border-gray-300 rounded-full group-hover:border-indigo-400 transition-colors"
                  ></div>
                </div>

                <div class="flex items-start space-x-4">
                  <!-- University Avatar -->
                  <div class="flex-shrink-0">
                    <div
                      class="w-16 h-16 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-xl flex items-center justify-center shadow-lg"
                    >
                      <span class="text-white text-xl font-bold">
                        {{ account.university?.name?.charAt(0) || 'U' }}
                      </span>
                    </div>
                  </div>

                  <!-- Account Details -->
                  <div class="flex-1 min-w-0">
                    <div class="flex items-start justify-between">
                      <div>
                        <h4 class="text-lg font-semibold text-gray-900 mb-1">
                          {{ account.university?.name }}
                        </h4>
                        <div class="flex items-center space-x-2 mb-2">
                          <span
                            class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-indigo-100 text-indigo-800"
                          >
                            {{ account.role?.name || 'No role assigned' }}
                          </span>
                          <span
                            class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800"
                          >
                            {{ account.account_type }}
                          </span>
                        </div>
                        <div class="flex items-center text-sm text-gray-600">
                          <svg
                            class="w-4 h-4 mr-1"
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                          >
                            <path
                              stroke-linecap="round"
                              stroke-linejoin="round"
                              stroke-width="2"
                              d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"
                            />
                          </svg>
                          {{ account.department || 'No department specified' }}
                        </div>
                        <div
                          v-if="account.employee_id"
                          class="flex items-center text-sm text-gray-500 mt-1"
                        >
                          <svg
                            class="w-4 h-4 mr-1"
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                          >
                            <path
                              stroke-linecap="round"
                              stroke-linejoin="round"
                              stroke-width="2"
                              d="M10 6H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V8a2 2 0 00-2-2h-5m-4 0V5a2 2 0 114 0v1m-4 0a2 2 0 104 0m-5 8a2 2 0 100-4 2 2 0 000 4zm0 0c1.306 0 2.417.835 2.83 2M9 14a3.001 3.001 0 00-2.83 2M15 11h3m-3 4h2"
                            />
                          </svg>
                          Employee ID: {{ account.employee_id }}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Action Buttons -->
      <div class="mt-8 flex justify-center space-x-6">
        <button
          @click="logout"
          :disabled="submitting"
          class="px-8 py-3 border-2 border-gray-300 text-gray-700 font-medium rounded-xl hover:border-gray-400 hover:bg-gray-50 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <div class="flex items-center space-x-2">
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M10 19l-7-7m0 0l7-7m-7 7h18"
              />
            </svg>
            <span>Back to Login</span>
          </div>
        </button>
        <button
          @click="continueToDashboard"
          :disabled="!selectedAccount || submitting"
          class="px-8 py-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-medium rounded-xl hover:from-indigo-700 hover:to-purple-700 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg hover:shadow-xl transform hover:scale-105"
        >
          <div class="flex items-center space-x-2">
            <svg
              v-if="!submitting"
              class="w-5 h-5"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M13 7l5 5m0 0l-5 5m5-5H6"
              />
            </svg>
            <div v-else class="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
            <span>{{ submitting ? 'Switching...' : 'Continue to Dashboard' }}</span>
          </div>
        </button>
      </div>

      <!-- Error Message -->
      <div v-if="error" class="mt-6 max-w-2xl mx-auto">
        <div class="bg-red-50 border-l-4 border-red-400 p-6 rounded-r-xl">
          <div class="flex items-start">
            <div class="flex-shrink-0">
              <svg
                class="h-6 w-6 text-red-400"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.732-.833-2.5 0L4.314 15.5c-.77.833.192 2.5 1.732 2.5z"
                />
              </svg>
            </div>
            <div class="ml-4 flex-1">
              <h3 class="text-sm font-medium text-red-800">Error Loading Accounts</h3>
              <p class="mt-1 text-sm text-red-700">{{ error }}</p>
              <p class="mt-2 text-xs text-red-600">Check the browser console for more details.</p>
              <div class="mt-4 flex space-x-3">
                <button
                  @click="fetchAccounts"
                  :disabled="loading"
                  class="inline-flex items-center px-3 py-2 text-sm font-medium text-red-700 bg-red-100 rounded-lg hover:bg-red-200 disabled:opacity-50 transition-colors"
                >
                  <svg class="w-4 h-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
                    />
                  </svg>
                  Retry
                </button>
                <button
                  @click="clearStorageAndRetry"
                  :disabled="loading"
                  class="inline-flex items-center px-3 py-2 text-sm font-medium text-gray-700 bg-gray-100 rounded-lg hover:bg-gray-200 disabled:opacity-50 transition-colors"
                >
                  <svg class="w-4 h-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                    />
                  </svg>
                  Clear & Retry
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/services/api'

export default {
  name: 'AccountSelection',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()

    const accounts = ref([])
    const selectedAccount = ref(null)
    const selectedUniversity = ref(null)
    const loading = ref(true)
    const submitting = ref(false)
    const error = ref('')

    const fetchAccounts = async () => {
      try {
        loading.value = true
        error.value = ''

        // Check if user is authenticated
        if (!authStore.isAuthenticated) {
          error.value = 'You are not authenticated. Please login again.'
          router.push('/login')
          return
        }

        // Get the university_id from the login response or localStorage
        let universityId = authStore.activeAccount?.university?.id

        if (!universityId) {
          const storedUniversityId = localStorage.getItem('selected_university_id')
          if (storedUniversityId && storedUniversityId !== 'null') {
            universityId = storedUniversityId // No need to parse - it's already a string
          }
        }

        if (!universityId) {
          error.value = 'No university selected. Please login again.'
          return
        }

        selectedUniversity.value = authStore.activeAccount?.university
        if (!selectedUniversity.value) {
          try {
            const storedUniversity = localStorage.getItem('selected_university')
            if (storedUniversity && storedUniversity !== 'null') {
              selectedUniversity.value = JSON.parse(storedUniversity)
            }
          } catch (parseError) {
            console.error('Error parsing selected_university from localStorage:', parseError)
          }
        }

        console.log('Fetching accounts for university:', universityId)

        // Fetch accounts with filters: university_id, account_type=staff, status=active
        const response = await api.get('/sessionless/user-accounts/', {
          params: {
            university_id: universityId,
            account_type: 'staff',
            status: 'active'
          }
        })

        console.log('API Response:', response.data)

        // Validate response data
        if (response.data && Array.isArray(response.data.accounts)) {
          accounts.value = response.data.accounts

          // If only one account, auto-select it
          if (accounts.value.length === 1) {
            selectedAccount.value = accounts.value[0]
          }
        } else {
          console.warn('Unexpected response format:', response.data)
          accounts.value = []
          error.value = 'Invalid response format from server.'
        }
      } catch (err) {
        console.error('Error fetching accounts:', err)
        console.error('Error details:', {
          message: err.message,
          response: err.response?.data,
          status: err.response?.status,
          headers: err.response?.headers
        })

        if (err.response?.status === 401) {
          error.value = 'Your session has expired. Please login again.'
          authStore.logout()
          router.push('/login')
        } else if (err.response?.status === 403) {
          error.value = 'You do not have permission to access accounts.'
        } else if (err.response?.data) {
          // Try to extract error message from response
          if (typeof err.response.data === 'string') {
            error.value = 'Server error: ' + err.response.data.substring(0, 100)
          } else if (err.response.data.error) {
            error.value = err.response.data.error
          } else {
            error.value = 'Failed to load accounts. Please try again.'
          }
        } else {
          error.value = 'Failed to load accounts. Please check your connection and try again.'
        }
      } finally {
        loading.value = false
      }
    }

    const selectAccount = account => {
      selectedAccount.value = account
    }

    const continueToDashboard = async () => {
      if (!selectedAccount.value) return

      try {
        submitting.value = true
        error.value = ''

        // Switch to the selected account
        const result = await authStore.switchAccount(selectedAccount.value.id)

        if (result.success) {
          // Store the selected account and university for future reference
          localStorage.setItem('selected_account_id', selectedAccount.value.id)
          localStorage.setItem('selected_university_id', selectedAccount.value.university.id)
          localStorage.setItem(
            'selected_university',
            JSON.stringify(selectedAccount.value.university)
          )

          // Redirect to dashboard
          router.push('/dashboard')
        } else {
          error.value = result.error || 'Failed to switch account. Please try again.'
        }
      } catch (err) {
        console.error('Error switching account:', err)
        error.value = 'Failed to switch account. Please try again.'
      } finally {
        submitting.value = false
      }
    }

    const logout = () => {
      authStore.logout()
      router.push('/login')
    }

    const clearStorageAndRetry = () => {
      console.log('Clearing localStorage and retrying...')
      // Clear potentially corrupted data
      localStorage.removeItem('selected_university_id')
      localStorage.removeItem('selected_university')
      localStorage.removeItem('selected_account_id')

      // Try to reinitialize auth
      authStore.initializeAuth()

      // Retry fetching accounts
      fetchAccounts()
    }

    onMounted(() => {
      console.log('AccountSelection mounted')
      console.log('Auth store state:', {
        isAuthenticated: authStore.isAuthenticated,
        user: authStore.user,
        activeAccount: authStore.activeAccount,
        token: authStore.token
      })
      console.log('LocalStorage data:', {
        selected_university_id: localStorage.getItem('selected_university_id'),
        selected_university: localStorage.getItem('selected_university'),
        token: localStorage.getItem('token'),
        user: localStorage.getItem('user')
      })
      fetchAccounts()
    })

    return {
      accounts,
      selectedAccount,
      selectedUniversity,
      loading,
      submitting,
      error,
      selectAccount,
      continueToDashboard,
      logout,
      clearStorageAndRetry
    }
  }
}
</script>
