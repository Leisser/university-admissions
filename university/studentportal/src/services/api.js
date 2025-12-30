import axios from 'axios'
import { useToast } from 'vue-toastification'

const toast = useToast()

// Create axios instance
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true, // Important for Django session cookies
  xsrfCookieName: 'csrftoken',
  xsrfHeaderName: 'X-CSRFToken'
})

// Request interceptor
api.interceptors.request.use(
  async (config) => {
    // Import auth store dynamically to avoid circular dependency
    try {
      const { useAuthStore } = await import('@/stores/auth')
      const authStore = useAuthStore()
      
      // Add Bearer token for sessionless endpoints, but only if it's not a session-based placeholder
      if (config.url?.includes('/sessionless/') && authStore.token && 
          authStore.token !== 'session-based' && 
          authStore.token !== 'session-active') {
        config.headers['Authorization'] = `Bearer ${authStore.token}`
      } else if (['post', 'put', 'patch', 'delete'].includes(config.method?.toLowerCase())) {
        // Add CSRF token for session-based endpoints
        const csrfToken = getCookie('csrftoken')
        if (csrfToken) {
          config.headers['X-CSRFToken'] = csrfToken
        }
      }
    } catch (error) {
      // If auth store is not available, just add CSRF token
      if (['post', 'put', 'patch', 'delete'].includes(config.method?.toLowerCase())) {
        const csrfToken = getCookie('csrftoken')
        if (csrfToken) {
          config.headers['X-CSRFToken'] = csrfToken
        }
      }
    }
    
    // Add loading indicator
    if (config.showLoading !== false) {
      // You can add a global loading indicator here
    }
    
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Helper function to get cookies
function getCookie(name) {
  let cookieValue = null
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';')
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim()
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1))
        break
      }
    }
  }
  return cookieValue
}

// Response interceptor
api.interceptors.response.use(
  (response) => {
    // Handle successful responses - update last activity for authenticated requests
    if (response.config.withCredentials) {
      // Import auth store dynamically to avoid circular dependency
      import('@/stores/auth').then(({ useAuthStore }) => {
        const authStore = useAuthStore()
        authStore.extendSession()
      }).catch(() => {
        // Ignore if store is not available
      })
    }
    return response
  },
  (error) => {
    // Handle errors
    const { response } = error
    
    if (response) {
      const { status, data } = response
      
      switch (status) {
        case 401:
          // Unauthorized - clear auth data and redirect to login
          const authKeys = [
            'student_portal_token',
            'student_portal_user', 
            'student_portal_active_account',
            'student_portal_session_start',
            'student_portal_last_activity'
          ]
          authKeys.forEach(key => localStorage.removeItem(key))
          
          // Clear session cookies
          document.cookie = 'sessionid=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;'
          document.cookie = 'csrftoken=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;'
          
          // Only redirect if not already on login page
          if (window.location.pathname !== '/login') {
            window.location.href = '/login'
            toast.error('Session expired. Please login again.')
          }
          break
          
        case 403:
          // Forbidden
          toast.error('You do not have permission to perform this action.')
          break
          
        case 404:
          // Not found
          toast.error('The requested resource was not found.')
          break
          
        case 422:
          // Validation error
          if (data.errors) {
            Object.values(data.errors).forEach(errorArray => {
              errorArray.forEach(error => {
                toast.error(error)
              })
            })
          } else if (data.error) {
            toast.error(data.error)
          }
          break
          
        case 500:
          // Server error
          toast.error('A server error occurred. Please try again later.')
          break
          
        default:
          // Other errors
          if (data?.error) {
            toast.error(data.error)
          } else if (data?.message) {
            toast.error(data.message)
          } else {
            toast.error('An unexpected error occurred.')
          }
      }
    } else if (error.request) {
      // Network error
      toast.error('Network error. Please check your connection.')
    } else {
      // Other error
      toast.error('An unexpected error occurred.')
    }
    
    return Promise.reject(error)
  }
)

// API methods
export const authAPI = {
  login: (credentials) => api.post('/sessionless/login/', credentials), // Updated to sessionless endpoint
  register: (userData) => api.post('/auth/register/', userData),
  initiateStudentIdLogin: (data) => api.post('/auth/initiate-student-id-login/', data),
  getCurrentUser: () => api.get('/sessionless/current-user/'), // Updated to sessionless endpoint
  switchAccount: (data) => api.post('/sessionless/switch-account/', data), // Updated to sessionless endpoint
  getUserAccounts: () => api.get('/sessionless/user-accounts/'), // Updated to sessionless endpoint
  logout: () => api.post('/sessionless/logout/') // Updated to sessionless endpoint
}

export const universitiesAPI = {
  getAll: () => api.get('/universities/'),
  getById: (id) => api.get(`/universities/${id}/`),
  getPrograms: (id) => api.get(`/admissions/programs/?university=${id}`),
  getIntakes: (id) => api.get(`/admissions/intakes/?program=${id}`)
}

export const applicationsAPI = {
  getAll: (params = {}) => api.get('/admissions/applications/', { params }),
  getById: (id) => api.get(`/admissions/applications/${id}/`),
  create: (data) => api.post('/admissions/applications/', data),
  update: (id, data) => api.put(`/admissions/applications/${id}/`, data),
  delete: (id) => api.delete(`/admissions/applications/${id}/`),
  submit: (id) => api.post(`/admissions/applications/${id}/submit/`),
  withdraw: (id) => api.post(`/admissions/applications/${id}/withdraw/`),
  getStatus: (id) => api.get(`/admissions/applications/${id}/status/`),
  getRequirements: (id) => api.get(`/admissions/applications/${id}/requirements/`),
  checkQualifications: (id) => api.get(`/admissions/applications/${id}/check_qualifications/`)
}

export const documentsAPI = {
  getAll: (params = {}) => api.get('/admissions/documents/', { params }),
  getById: (id) => api.get(`/admissions/documents/${id}/`),
  upload: (data) => api.post('/admissions/documents/', data, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  update: (id, data) => api.put(`/admissions/documents/${id}/`, data),
  delete: (id) => api.delete(`/admissions/documents/${id}/`),
  verify: (id) => api.post(`/admissions/documents/${id}/verify/`),
  getByApplication: (applicationId) => api.get(`/admissions/applications/${applicationId}/documents/`)
}

export const programsAPI = {
  getAll: (params = {}) => api.get('/admissions/programs/', { params }),
  getById: (id) => api.get(`/admissions/programs/${id}/`),
  getRequirements: (id) => api.get(`/admissions/programs/${id}/requirements/`),
  getIntakes: (id) => api.get(`/admissions/programs/${id}/intakes/`)
}

export const intakesAPI = {
  getAll: (params = {}) => api.get('/admissions/intakes/', { params }),
  getById: (id) => api.get(`/admissions/intakes/${id}/`),
  getPrograms: (id) => api.get(`/admissions/intakes/${id}/programs/`)
}

export const paymentsAPI = {
  getAll: (params = {}) => api.get('/finance/payments/', { params }),
  getById: (id) => api.get(`/finance/payments/${id}/`),
  create: (data) => api.post('/finance/payments/', data),
  getInvoices: (params = {}) => api.get('/finance/invoices/', { params }),
  getInvoiceById: (id) => api.get(`/finance/invoices/${id}/`),
  getPaymentMethods: () => api.get('/finance/payment-methods/')
}

export const profileAPI = {
  getProfile: () => api.get('/users/profile/'),
  updateProfile: (data) => api.put('/users/profile/', data),
  updatePassword: (data) => api.post('/users/change-password/', data),
  uploadAvatar: (data) => api.post('/users/avatar/', data, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export const enrollmentAPI = {
  getEnrollment: (id) => api.get(`/admissions/enrollments/${id}/`),
  getEnrollmentDocuments: (id) => api.get(`/admissions/enrollments/${id}/documents/`),
  uploadEnrollmentDocument: (id, data) => api.post(`/admissions/enrollments/${id}/documents/`, data, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  completeEnrollment: (id) => api.post(`/admissions/enrollments/${id}/complete/`)
}

// Utility functions
export const handleApiError = (error) => {
  if (error.response) {
    return error.response.data
  } else if (error.request) {
    return { error: 'Network error. Please check your connection.' }
  } else {
    return { error: 'An unexpected error occurred.' }
  }
}

export const showSuccessMessage = (message) => {
  toast.success(message)
}

export const showErrorMessage = (message) => {
  toast.error(message)
}

export const showWarningMessage = (message) => {
  toast.warning(message)
}

export const showInfoMessage = (message) => {
  toast.info(message)
}

export default api
