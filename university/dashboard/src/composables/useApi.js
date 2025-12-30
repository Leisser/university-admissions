import { ref } from 'vue'
import api from '@/services/api'

export function useApi() {
  const loading = ref(false)
  const error = ref(null)
  const data = ref(null)

  // Generic API request function
  const request = async (apiCall, showLoading = true) => {
    if (showLoading) loading.value = true
    error.value = null

    try {
      const response = await apiCall()
      data.value = response.data
      return response
    } catch (err) {
      error.value = err.response?.data?.error || err.message || 'An error occurred'
      throw err
    } finally {
      if (showLoading) loading.value = false
    }
  }

  // GET request
  const get = async (url, params = {}, showLoading = true) => {
    return request(() => api.get(url, { params }), showLoading)
  }

  // POST request
  const post = async (url, payload = {}, showLoading = true) => {
    return request(() => api.post(url, payload), showLoading)
  }

  // PUT request
  const put = async (url, payload = {}, showLoading = true) => {
    return request(() => api.put(url, payload), showLoading)
  }

  // PATCH request
  const patch = async (url, payload = {}, showLoading = true) => {
    return request(() => api.patch(url, payload), showLoading)
  }

  // DELETE request
  const del = async (url, showLoading = true) => {
    return request(() => api.delete(url), showLoading)
  }

  // Clear error
  const clearError = () => {
    error.value = null
  }

  // Reset all state
  const reset = () => {
    loading.value = false
    error.value = null
    data.value = null
  }

  return {
    loading,
    error,
    data,
    request,
    get,
    post,
    put,
    patch,
    delete: del,
    clearError,
    reset
  }
}

// Specialized composable for form submissions
export function useFormSubmission(apiCall, options = {}) {
  const {
    onSuccess = () => {},
    onError = () => {},
    showSuccessMessage = true,
    successMessage = 'Operation completed successfully',
    resetForm = null
  } = options

  const { loading, error, request } = useApi()

  const submit = async payload => {
    try {
      const response = await request(() => apiCall(payload))

      if (showSuccessMessage) {
        // You can integrate with a toast notification system here
        console.log(successMessage)
      }

      if (resetForm && typeof resetForm === 'function') {
        resetForm()
      }

      onSuccess(response)
      return response
    } catch (err) {
      onError(err)
      throw err
    }
  }

  return {
    loading,
    error,
    submit
  }
}
