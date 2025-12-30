import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/services/api'

// Storage keys
const STORAGE_KEYS = {
  TOKEN: 'student_portal_token',
  USER: 'student_portal_user',
  ACTIVE_ACCOUNT: 'student_portal_active_account',
  SESSION_START: 'student_portal_session_start',
  LAST_ACTIVITY: 'student_portal_last_activity'
}

// Session timeout (24 hours)
const SESSION_TIMEOUT = 24 * 60 * 60 * 1000

// Helper functions for secure storage
const secureStorage = {
  setItem: (key, value) => {
    try {
      const data = {
        value,
        timestamp: Date.now()
      }
      localStorage.setItem(key, JSON.stringify(data))
    } catch (error) {
      console.error('Failed to save to localStorage:', error)
    }
  },
  
  getItem: (key) => {
    try {
      const item = localStorage.getItem(key)
      if (!item) return null
      
      const data = JSON.parse(item)
      
      // Check if data is expired (older than 7 days)
      const maxAge = 7 * 24 * 60 * 60 * 1000
      if (Date.now() - data.timestamp > maxAge) {
        localStorage.removeItem(key)
        return null
      }
      
      return data.value
    } catch (error) {
      console.error('Failed to read from localStorage:', error)
      localStorage.removeItem(key)
      return null
    }
  },
  
  removeItem: (key) => {
    try {
      localStorage.removeItem(key)
    } catch (error) {
      console.error('Failed to remove from localStorage:', error)
    }
  },
  
  clear: () => {
    try {
      Object.values(STORAGE_KEYS).forEach(key => {
        localStorage.removeItem(key)
      })
    } catch (error) {
      console.error('Failed to clear localStorage:', error)
    }
  }
}

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref(null)
  const token = ref(null)
  const activeAccount = ref(null)
  const universities = ref([])
  const loading = ref(false)
  const error = ref(null)
  const sessionStart = ref(null)
  const lastActivity = ref(null)

  // Getters
  const isAuthenticated = computed(() => {
    // User is authenticated if they have a user object AND (a valid token OR session-based auth)
    if (!user.value) return false
    
    // Check if session is still valid
    if (lastActivity.value && Date.now() - lastActivity.value > SESSION_TIMEOUT) {
      return false
    }
    
    // Accept various session indicators
    return !!token.value && (
      token.value === 'session-based' || 
      token.value === 'session-active' || 
      (typeof token.value === 'string' && token.value.length > 0)
    )
  })
  
  const isStudent = computed(() => activeAccount.value?.account_type === 'student')
  const isApplicant = computed(() => activeAccount.value?.account_type === 'applicant')
  
  const userFullName = computed(() => {
    if (!user.value) return ''
    return `${user.value.first_name} ${user.value.last_name}`.trim()
  })
  
  const sessionDuration = computed(() => {
    if (!sessionStart.value) return 0
    return Date.now() - sessionStart.value
  })
  
  const isSessionExpired = computed(() => {
    if (!lastActivity.value) return false
    return Date.now() - lastActivity.value > SESSION_TIMEOUT
  })

  // Actions
  const initializeAuth = async () => {
    try {
      // Load persisted data
      const persistedToken = secureStorage.getItem(STORAGE_KEYS.TOKEN)
      const persistedUser = secureStorage.getItem(STORAGE_KEYS.USER)
      const persistedAccount = secureStorage.getItem(STORAGE_KEYS.ACTIVE_ACCOUNT)
      const persistedSessionStart = secureStorage.getItem(STORAGE_KEYS.SESSION_START)
      const persistedLastActivity = secureStorage.getItem(STORAGE_KEYS.LAST_ACTIVITY)
      
      if (persistedToken && persistedUser) {
        // Check if session is still valid
        if (persistedLastActivity && Date.now() - persistedLastActivity > SESSION_TIMEOUT) {
          console.log('Session expired, clearing auth data')
          clearAuthData()
          return false
        }
        
        // Restore session
        token.value = persistedToken
        user.value = persistedUser
        activeAccount.value = persistedAccount
        sessionStart.value = persistedSessionStart
        lastActivity.value = persistedLastActivity
        
        // Update last activity
        updateLastActivity()
        
        // Verify session is still valid by fetching current user
        try {
          await fetchCurrentUser()
          console.log('Auth initialized successfully')
          return true
        } catch (error) {
          console.error('Session validation failed:', error)
          clearAuthData()
          return false
        }
      }
      
      return false
    } catch (error) {
      console.error('Failed to initialize auth:', error)
      clearAuthData()
      return false
    }
  }
  
  const updateLastActivity = () => {
    lastActivity.value = Date.now()
    secureStorage.setItem(STORAGE_KEYS.LAST_ACTIVITY, lastActivity.value)
  }
  
  const startSession = () => {
    sessionStart.value = Date.now()
    lastActivity.value = Date.now()
    secureStorage.setItem(STORAGE_KEYS.SESSION_START, sessionStart.value)
    secureStorage.setItem(STORAGE_KEYS.LAST_ACTIVITY, lastActivity.value)
  }
  
  const clearAuthData = () => {
    user.value = null
    token.value = null
    activeAccount.value = null
    sessionStart.value = null
    lastActivity.value = null
    error.value = null
    
    secureStorage.clear()
    // No need to delete Authorization header for Django sessions
  }

  const login = async (credentials) => {
    loading.value = true
    error.value = null

    try {
      // Use sessionless login endpoint (same as Dashboard)
      const response = await api.post('/sessionless/login/', credentials)
      const { user: userData, active_account, roles, permissions, api_token, uses_session } = response.data
      
      // Handle both token-based and session-based authentication
      if (api_token) {
        token.value = api_token
        secureStorage.setItem(STORAGE_KEYS.TOKEN, api_token)
      } else if (uses_session) {
        token.value = 'session-based'
        secureStorage.setItem(STORAGE_KEYS.TOKEN, 'session-based')
      } else {
        token.value = 'session-active' // Fallback
        secureStorage.setItem(STORAGE_KEYS.TOKEN, 'session-active')
      }

      user.value = userData
      activeAccount.value = active_account
      
      // Persist user and account data
      secureStorage.setItem(STORAGE_KEYS.USER, userData)
      if (active_account) {
        secureStorage.setItem(STORAGE_KEYS.ACTIVE_ACCOUNT, active_account)
      }
      if (roles) {
        secureStorage.setItem('student_portal_roles', JSON.stringify(roles))
      }
      if (permissions) {
        secureStorage.setItem('student_portal_permissions', JSON.stringify(permissions))
      }
      
      // Start new session
      startSession()
      
      return { success: true, data: response.data }
    } catch (err) {
      error.value = err.response?.data?.error || 'Login failed'
      return { success: false, error: error.value }
    } finally {
      loading.value = false
    }
  }

  const initiateStudentIdLogin = async (studentId, universityId, preferredMethod = 'email') => {
    loading.value = true
    error.value = null

    try {
      const response = await api.post('/auth/initiate-student-id-login/', {
        student_id: studentId,
        university_id: universityId,
        preferred_method: preferredMethod
      })
      
      return { success: true, data: response.data }
    } catch (err) {
      error.value = err.response?.data?.error || 'Failed to initiate student ID login'
      return { success: false, error: error.value }
    } finally {
      loading.value = false
    }
  }

  const completeStudentIdLogin = async (studentId, tokenValue, universityId) => {
    loading.value = true
    error.value = null

    try {
      // Use sessionless login endpoint
      const response = await api.post('/sessionless/login/', {
        identifier: studentId,
        token: tokenValue,
        university_id: universityId,
        login_method: 'student_id'
      })
      
      const { user: userData, active_account, roles, permissions, api_token, uses_session } = response.data
      
      // Handle both token-based and session-based authentication
      if (api_token) {
        token.value = api_token
        secureStorage.setItem(STORAGE_KEYS.TOKEN, api_token)
      } else if (uses_session) {
        token.value = 'session-based'
        secureStorage.setItem(STORAGE_KEYS.TOKEN, 'session-based')
      } else {
        token.value = 'session-active'
        secureStorage.setItem(STORAGE_KEYS.TOKEN, 'session-active')
      }

      user.value = userData
      activeAccount.value = active_account
      
      // Persist user and account data
      secureStorage.setItem(STORAGE_KEYS.USER, userData)
      if (active_account) {
        secureStorage.setItem(STORAGE_KEYS.ACTIVE_ACCOUNT, active_account)
      }
      if (roles) {
        secureStorage.setItem('student_portal_roles', JSON.stringify(roles))
      }
      if (permissions) {
        secureStorage.setItem('student_portal_permissions', JSON.stringify(permissions))
      }
      
      // Start new session
      startSession()
      
      return { success: true, data: response.data }
    } catch (err) {
      error.value = err.response?.data?.error || 'Student ID login failed'
      return { success: false, error: error.value }
    } finally {
      loading.value = false
    }
  }

  const register = async (userData) => {
    loading.value = true
    error.value = null

    try {
      const response = await api.post('/auth/register/', userData)
      
      // For Django sessions, we don't need to store the token
      token.value = 'session-active' // Just a flag to indicate session is active

      user.value = response.data.user
      activeAccount.value = response.data.active_account
      
      // Persist user and account data
      secureStorage.setItem(STORAGE_KEYS.USER, response.data.user)
      secureStorage.setItem(STORAGE_KEYS.ACTIVE_ACCOUNT, response.data.active_account)
      secureStorage.setItem(STORAGE_KEYS.TOKEN, 'session-active')
      
      // Start new session
      startSession()
      
      return { success: true, data: response.data }
    } catch (err) {
      error.value = err.response?.data?.error || 'Registration failed'
      return { success: false, error: error.value }
    } finally {
      loading.value = false
    }
  }

  const fetchCurrentUser = async () => {
    if (!token.value) return

    try {
      // Use sessionless endpoint
      const response = await api.get('/sessionless/current-user/')
      
      const { user: userData, active_account, roles, permissions } = response.data
      
      user.value = userData
      activeAccount.value = active_account
      
      // Update persisted data
      secureStorage.setItem(STORAGE_KEYS.USER, userData)
      if (active_account) {
        secureStorage.setItem(STORAGE_KEYS.ACTIVE_ACCOUNT, active_account)
      }
      if (roles) {
        secureStorage.setItem('student_portal_roles', JSON.stringify(roles))
      }
      if (permissions) {
        secureStorage.setItem('student_portal_permissions', JSON.stringify(permissions))
      }
      
      // Update last activity
      updateLastActivity()
      
      return response.data
    } catch (err) {
      console.error('Failed to fetch current user:', err)
      throw err
    }
  }

  const switchAccount = async (accountId) => {
    loading.value = true
    error.value = null

    try {
      // Use sessionless endpoint
      const response = await api.post('/sessionless/switch-account/', {
        account_id: accountId
      })
      
      activeAccount.value = response.data.active_account
      
      // Update persisted account data
      if (response.data.active_account) {
        secureStorage.setItem(STORAGE_KEYS.ACTIVE_ACCOUNT, response.data.active_account)
      }
      
      // Update last activity
      updateLastActivity()
      
      return { success: true, data: response.data }
    } catch (err) {
      error.value = err.response?.data?.error || 'Failed to switch account'
      return { success: false, error: error.value }
    } finally {
      loading.value = false
    }
  }

  const getUserAccounts = async () => {
    try {
      // Use sessionless endpoint
      const response = await api.get('/sessionless/user-accounts/')
      
      // Update last activity
      updateLastActivity()
      
      return response.data.accounts || []
    } catch (err) {
      console.error('Failed to fetch user accounts:', err)
      return []
    }
  }

  const fetchUniversities = async () => {
    try {
      const response = await api.get('/public/universities/')
      universities.value = response.data
      return universities.value
    } catch (err) {
      console.error('Failed to fetch universities from public endpoint:', err)
      // Fallback: try the old endpoint if public endpoint fails
      try {
        const response = await api.get('/universities/')
        universities.value = response.data.results || response.data
        return universities.value
      } catch (fallbackErr) {
        console.error('Failed to fetch universities from fallback:', fallbackErr)
        return []
      }
    }
  }

  const logout = async () => {
    try {
      // Call logout endpoint if session exists
      if (token.value) {
        try {
          await api.post('/auth/logout/')
        } catch (err) {
          console.warn('Logout API call failed:', err)
        }
      }
    } catch (error) {
      console.warn('Logout error:', error)
    } finally {
      // Clear all auth data regardless of API call success
      clearAuthData()
      universities.value = []
      
      // Clear Django session cookies
      document.cookie = 'sessionid=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;'
      document.cookie = 'csrftoken=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;'
    }
  }
  
  const checkSessionExpiry = () => {
    if (isSessionExpired.value) {
      console.log('Session expired, logging out')
      logout()
      return true
    }
    return false
  }
  
  const extendSession = () => {
    if (isAuthenticated.value) {
      updateLastActivity()
    }
  }

  const clearError = () => {
    error.value = null
  }

  return {
    // State
    user,
    token,
    activeAccount,
    universities,
    loading,
    error,
    sessionStart,
    lastActivity,
    
    // Getters
    isAuthenticated,
    isStudent,
    isApplicant,
    userFullName,
    sessionDuration,
    isSessionExpired,
    
    // Actions
    initializeAuth,
    login,
    initiateStudentIdLogin,
    completeStudentIdLogin,
    register,
    fetchCurrentUser,
    switchAccount,
    getUserAccounts,
    fetchUniversities,
    logout,
    clearError,
    updateLastActivity,
    startSession,
    clearAuthData,
    checkSessionExpiry,
    extendSession
  }
})
