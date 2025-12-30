import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref(null)
  const token = ref(localStorage.getItem('token'))
  const activeAccount = ref(null)
  const isLoading = ref(false)

  // Getters
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  const userRoles = computed(() => activeAccount.value?.roles || [])
  const userPermissions = computed(() => {
    if (!activeAccount.value?.roles) return []
    return activeAccount.value.roles.flatMap(role => role.permissions || [])
  })
  const currentUniversity = computed(() => activeAccount.value?.university || null)

  // Actions
  const initializeAuth = async () => {
    if (token.value) {
      try {
        await fetchCurrentUser()
      } catch (error) {
        console.error('Failed to initialize auth:', error)
        logout()
      }
    }
  }

  const login = async (credentials) => {
    isLoading.value = true
    try {
      const response = await axios.post('/api/auth/login/', credentials)
      const { token: newToken, user: userData, active_account } = response.data
      
      token.value = newToken
      user.value = userData
      activeAccount.value = active_account
      
      localStorage.setItem('token', newToken)
      axios.defaults.headers.common['Authorization'] = `Bearer ${newToken}`
      
      return { success: true, data: response.data }
    } catch (error) {
      console.error('Login error:', error)
      return { 
        success: false, 
        error: error.response?.data?.message || 'Login failed' 
      }
    } finally {
      isLoading.value = false
    }
  }

  const setUser = (userData) => {
    user.value = userData
    token.value = 'mock-token-' + Date.now()
    activeAccount.value = {
      id: userData.id,
      user: userData,
      roles: [{ name: userData.role, permissions: [] }]
    }
    localStorage.setItem('token', token.value)
  }

  const logout = () => {
    user.value = null
    token.value = null
    activeAccount.value = null
    localStorage.removeItem('token')
    delete axios.defaults.headers.common['Authorization']
  }

  const fetchCurrentUser = async () => {
    if (!token.value) return

    try {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
      const response = await axios.get('/api/auth/current-user/')
      const { user: userData, active_account } = response.data
      
      user.value = userData
      activeAccount.value = active_account
      
      return response.data
    } catch (error) {
      console.error('Failed to fetch current user:', error)
      throw error
    }
  }

  const switchAccount = async (accountId) => {
    try {
      const response = await axios.post('/api/auth/switch-account/', {
        account_id: accountId
      })
      
      const { active_account } = response.data
      activeAccount.value = active_account
      
      return { success: true, data: response.data }
    } catch (error) {
      console.error('Account switch error:', error)
      return { 
        success: false, 
        error: error.response?.data?.message || 'Account switch failed' 
      }
    }
  }

  const updateProfile = async (profileData) => {
    try {
      const response = await axios.patch('/api/users/me/', profileData)
      user.value = { ...user.value, ...response.data }
      return { success: true, data: response.data }
    } catch (error) {
      console.error('Profile update error:', error)
      return { 
        success: false, 
        error: error.response?.data?.message || 'Profile update failed' 
      }
    }
  }

  const changePassword = async (passwordData) => {
    try {
      await axios.post('/api/auth/change-password/', passwordData)
      return { success: true }
    } catch (error) {
      console.error('Password change error:', error)
      return { 
        success: false, 
        error: error.response?.data?.message || 'Password change failed' 
      }
    }
  }

  // Setup axios interceptor for token refresh
  axios.interceptors.response.use(
    (response) => response,
    async (error) => {
      if (error.response?.status === 401 && token.value) {
        // Token expired, logout user
        logout()
        window.location.href = '/login'
      }
      return Promise.reject(error)
    }
  )

  return {
    // State
    user,
    token,
    activeAccount,
    isLoading,
    
    // Getters
    isAuthenticated,
    userRoles,
    userPermissions,
    currentUniversity,
    
    // Actions
    initializeAuth,
    login,
    setUser,
    logout,
    fetchCurrentUser,
    switchAccount,
    updateProfile,
    changePassword
  }
})
