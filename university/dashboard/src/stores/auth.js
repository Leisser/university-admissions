import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/services/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token'))
  const activeAccount = ref(null)
  const accounts = ref([])

  const isAuthenticated = computed(() => {
    // User is authenticated if they have a user object AND (a valid token OR session-based auth)
    return !!user.value && (!!token.value || token.value === 'session-based')
  })

  const login = async credentials => {
    try {
      // Use session-less login endpoint
      const response = await api.post('/sessionless/login/', credentials)
      const { user: userData, active_account, roles, permissions, api_token, uses_session } = response.data

      user.value = userData
      activeAccount.value = active_account
      
      // Handle both token-based and session-based authentication
      if (api_token) {
        token.value = api_token
        localStorage.setItem('token', api_token)
      } else if (uses_session) {
        token.value = 'session-based'
        localStorage.setItem('token', 'session-based')
      } else {
        token.value = null
        localStorage.removeItem('token')
      }

      // Store additional user data
      localStorage.setItem('user', JSON.stringify(userData))
      if (active_account) {
        localStorage.setItem('active_account', JSON.stringify(active_account))
      }
      if (roles) {
        localStorage.setItem('user_roles', JSON.stringify(roles))
      }
      if (permissions) {
        localStorage.setItem('user_permissions', JSON.stringify(permissions))
      }

      return {
        success: true,
        data: response.data,
        message: response.data.message || 'Login successful'
      }
    } catch (error) {
      const errorData = error.response?.data
      return {
        success: false,
        error: errorData?.error || 'Login failed',
        errorCode: errorData?.error_code || 'UNKNOWN_ERROR',
        details: errorData?.details || 'An unexpected error occurred. Please try again.',
        status: error.response?.status || 500
      }
    }
  }

  const initiateStudentIdLogin = async (studentId, universityId, preferredMethod = 'email') => {
    try {
      const response = await api.post('/auth/initiate-student-id-login/', {
        student_id: studentId,
        university_id: universityId,
        preferred_method: preferredMethod
      })
      return { success: true, data: response.data }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to initiate login'
      }
    }
  }

  const logout = () => {
    user.value = null
    token.value = null
    activeAccount.value = null
    accounts.value = []
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    localStorage.removeItem('active_account')
    localStorage.removeItem('user_roles')
    localStorage.removeItem('user_permissions')
  }

  // Permission checking methods
  const hasPermission = permissionCode => {
    if (!user.value) return false
    if (user.value.is_superuser) return true

    const permissions = JSON.parse(localStorage.getItem('user_permissions') || '[]')
    return permissions.includes(permissionCode) || permissions.includes('*')
  }

  const hasRole = roleName => {
    if (!user.value) return false
    if (user.value.is_superuser) return true

    const roles = JSON.parse(localStorage.getItem('user_roles') || '[]')
    return roles.some(role => role.name === roleName)
  }

  const hasAnyRole = roleNames => {
    if (!user.value) return false
    if (user.value.is_superuser) return true

    const roles = JSON.parse(localStorage.getItem('user_roles') || '[]')
    return roleNames.some(roleName => roles.some(role => role.name === roleName))
  }

  const canAccessDashboard = () => {
    return (
      hasPermission('dashboard.access') ||
      hasPermission('admin.access') ||
      hasPermission('staff.access') ||
      hasAnyRole(['Admin', 'Staff', 'Manager']) ||
      user.value?.is_superuser ||
      user.value?.is_staff
    )
  }

  const getCurrentUser = async () => {
    try {
      // Use session-less current user endpoint
      const response = await api.get('/sessionless/current-user/')
      const { user: userData, active_account, roles, permissions } = response.data

      // Update reactive values
      user.value = userData
      activeAccount.value = active_account

      // Update localStorage
      localStorage.setItem('user', JSON.stringify(userData))
      if (active_account) {
        localStorage.setItem('active_account', JSON.stringify(active_account))
      }
      if (roles) {
        localStorage.setItem('user_roles', JSON.stringify(roles))
      }
      if (permissions) {
        localStorage.setItem('user_permissions', JSON.stringify(permissions))
      }

      return { success: true, data: response.data }
    } catch (error) {
      // Only logout if it's an authentication error (401)
      if (error.response?.status === 401) {
        logout()
      }
      return { success: false, error: error.response?.data?.error || 'Failed to get user' }
    }
  }

  const getUserAccounts = async () => {
    try {
      // Use session-less user accounts endpoint
      const response = await api.get('/sessionless/user-accounts/')
      accounts.value = response.data.accounts
      return { success: true, data: response.data }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to get accounts'
      }
    }
  }

  const switchAccount = async accountId => {
    try {
      // Use session-less switch account endpoint
      const response = await api.post('/sessionless/switch-account/', {
        account_id: accountId
      })
      activeAccount.value = response.data.active_account
      return { success: true, data: response.data }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to switch account'
      }
    }
  }

  const initiateAccountMerge = async (primaryAccountId, secondaryAccountId) => {
    try {
      const response = await api.post('/auth/initiate-account-merge/', {
        primary_account_id: primaryAccountId,
        secondary_account_id: secondaryAccountId
      })
      return { success: true, data: response.data }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to initiate merge'
      }
    }
  }

  const verifyMergeToken = async (token, accountId) => {
    try {
      const response = await api.post('/auth/verify-merge-token/', {
        token,
        account_id: accountId
      })
      return { success: true, data: response.data }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to verify token'
      }
    }
  }

  const completeAccountMerge = async mergeRequestId => {
    try {
      const response = await api.post('/auth/complete-account-merge/', {
        merge_request_id: mergeRequestId
      })
      return { success: true, data: response.data }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to complete merge'
      }
    }
  }

  const getMergeRequests = async () => {
    try {
      const response = await api.get('/auth/merge-requests/')
      return { success: true, data: response.data }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || 'Failed to get merge requests'
      }
    }
  }

  // Initialize from localStorage
  const initializeAuth = () => {
    const storedUser = localStorage.getItem('user')
    const storedActiveAccount = localStorage.getItem('active_account')
    const storedUserRoles = localStorage.getItem('user_roles')
    const storedUserPermissions = localStorage.getItem('user_permissions')

    if (storedUser && token.value) {
      user.value = JSON.parse(storedUser)
    }

    if (storedActiveAccount) {
      activeAccount.value = JSON.parse(storedActiveAccount)
    }

    // Note: roles and permissions are stored but not restored to reactive refs
    // They're accessed directly from localStorage in the permission checking methods
  }

  return {
    user,
    token,
    activeAccount,
    accounts,
    isAuthenticated,
    login,
    initiateStudentIdLogin,
    logout,
    getCurrentUser,
    getUserAccounts,
    switchAccount,
    initiateAccountMerge,
    verifyMergeToken,
    completeAccountMerge,
    getMergeRequests,
    initializeAuth,
    // Permission and role checking methods
    hasPermission,
    hasRole,
    hasAnyRole,
    canAccessDashboard
  }
})
