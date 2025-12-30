import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  },
  withCredentials: true // Always include credentials
})

// Cache CSRF token to avoid fetching on every request
let csrfToken = null
let csrfTokenPromise = null

const getCSRFToken = async () => {
  if (csrfToken) {
    return csrfToken
  }

  if (csrfTokenPromise) {
    return csrfTokenPromise
  }

  csrfTokenPromise = fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000/api'}/auth/csrf/`, {
    method: 'GET',
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json'
    }
  })
    .then(response => {
      if (response.ok) {
        return response.json()
      }
      throw new Error('Failed to fetch CSRF token')
    })
    .then(data => {
      csrfToken = data.csrfToken
      csrfTokenPromise = null
      return csrfToken
    })
    .catch(error => {
      console.warn('Could not fetch CSRF token:', error)
      csrfTokenPromise = null
      return null
    })

  return csrfTokenPromise
}

// Request interceptor to add auth token and ensure credentials
api.interceptors.request.use(
  async config => {
    const authStore = useAuthStore()

    console.log('API Request - URL:', config.url)
    console.log('API Request - Method:', config.method)
    console.log('API Request - User authenticated:', authStore.isAuthenticated)
    console.log('API Request - With credentials:', config.withCredentials)

    // Add Bearer token for session-less endpoints, but only if it's not a session-based placeholder
    if (config.url?.includes('/sessionless/') && authStore.token && authStore.token !== 'session-based') {
      console.log('API Request - Adding Bearer token for session-less endpoint')
      config.headers['Authorization'] = `Bearer ${authStore.token}`
      console.log('API Request - Bearer token added to headers')
    } else if (['post', 'put', 'patch', 'delete'].includes(config.method?.toLowerCase())) {
      // Add CSRF token for session-based endpoints
      console.log('API Request - Adding CSRF token for:', config.method, config.url)
      const token = await getCSRFToken()
      console.log('API Request - CSRF token:', token ? 'Found' : 'Not found')
      if (token) {
        config.headers['X-CSRFToken'] = token
        console.log('API Request - CSRF token added to headers')
      }
    }

    console.log('API Request - Headers:', config.headers)
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// Response interceptor to handle auth errors
api.interceptors.response.use(
  response => {
    console.log('API Response - Status:', response.status, 'URL:', response.config.url)
    return response
  },
  error => {
    console.log('API Error - Status:', error.response?.status, 'URL:', error.config?.url)
    console.log('API Error - Response:', error.response?.data)
    console.log('API Error - Headers:', error.response?.headers)

    if (error.response?.status === 401) {
      console.log('API Error - 401 Unauthorized, logging out user')
      const authStore = useAuthStore()
      authStore.logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default api
