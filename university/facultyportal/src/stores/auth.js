import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const isAuthenticated = ref(false)
  const loading = ref(false)

  async function getCurrentUser() {
    loading.value = true
    try {
      // Use sessionless endpoint
      const response = await fetch('/api/sessionless/current-user/', {
        credentials: 'include',
      })

      if (response.ok) {
        const data = await response.json()
        // The backend returns: { user: {...}, active_account: {...}, faculty_profile: {...}, roles: [...], permissions: [...] }
        user.value = data
        isAuthenticated.value = true
        return { success: true, data }
      } else {
        user.value = null
        isAuthenticated.value = false
        return { success: false }
      }
    } catch (error) {
      console.error('Error fetching current user:', error)
      user.value = null
      isAuthenticated.value = false
      return { success: false, error }
    } finally {
      loading.value = false
    }
  }

  async function logout() {
    try {
      // Use sessionless endpoint
      await fetch('/api/sessionless/logout/', {
        method: 'POST',
        credentials: 'include',
      })
      user.value = null
      isAuthenticated.value = false
    } catch (error) {
      console.error('Error logging out:', error)
      // Clear local state even if API call fails
      user.value = null
      isAuthenticated.value = false
    }
  }

  function initializeAuth() {
    // Check if user is already authenticated
    getCurrentUser()
  }

  return {
    user,
    isAuthenticated,
    loading,
    getCurrentUser,
    logout,
    initializeAuth,
  }
})

