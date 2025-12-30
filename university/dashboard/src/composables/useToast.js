import { ref, reactive } from 'vue'

// Global toast state
const toasts = ref([])
let toastId = 0

export function useToast() {
  // Add a new toast
  const addToast = toast => {
    const id = ++toastId
    const toastData = {
      id,
      type: 'info', // info, success, warning, error
      title: '',
      message: '',
      duration: 5000, // Auto-dismiss after 5 seconds
      persistent: false, // If true, won't auto-dismiss
      actions: [], // Array of action buttons
      ...toast
    }

    toasts.value.push(toastData)

    // Auto-dismiss if not persistent
    if (!toastData.persistent && toastData.duration > 0) {
      setTimeout(() => {
        removeToast(id)
      }, toastData.duration)
    }

    return id
  }

  // Remove a toast by ID
  const removeToast = id => {
    const index = toasts.value.findIndex(toast => toast.id === id)
    if (index > -1) {
      toasts.value.splice(index, 1)
    }
  }

  // Clear all toasts
  const clearAll = () => {
    toasts.value = []
  }

  // Convenience methods for different toast types
  const success = (message, options = {}) => {
    return addToast({
      type: 'success',
      message,
      title: 'Success',
      ...options
    })
  }

  const error = (message, options = {}) => {
    return addToast({
      type: 'error',
      message,
      title: 'Error',
      duration: 0, // Don't auto-dismiss errors
      ...options
    })
  }

  const warning = (message, options = {}) => {
    return addToast({
      type: 'warning',
      message,
      title: 'Warning',
      ...options
    })
  }

  const info = (message, options = {}) => {
    return addToast({
      type: 'info',
      message,
      title: 'Info',
      ...options
    })
  }

  return {
    toasts: toasts.value,
    addToast,
    removeToast,
    clearAll,
    success,
    error,
    warning,
    info
  }
}

// Global toast composable for app-wide usage
export const useGlobalToast = () => {
  return {
    toasts,
    addToast: toast => {
      const id = ++toastId
      const toastData = {
        id,
        type: 'info',
        title: '',
        message: '',
        duration: 5000,
        persistent: false,
        actions: [],
        ...toast
      }

      toasts.value.push(toastData)

      if (!toastData.persistent && toastData.duration > 0) {
        setTimeout(() => {
          const index = toasts.value.findIndex(t => t.id === id)
          if (index > -1) {
            toasts.value.splice(index, 1)
          }
        }, toastData.duration)
      }

      return id
    },
    removeToast: id => {
      const index = toasts.value.findIndex(toast => toast.id === id)
      if (index > -1) {
        toasts.value.splice(index, 1)
      }
    },
    clearAll: () => {
      toasts.value = []
    }
  }
}
