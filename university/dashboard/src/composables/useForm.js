import { ref, reactive, computed } from 'vue'

export function useForm(initialData = {}, validationRules = {}) {
  const formData = reactive({ ...initialData })
  const errors = reactive({})
  const isSubmitting = ref(false)
  const isDirty = ref(false)

  // Computed property to check if form is valid
  const isValid = computed(() => {
    return (
      Object.keys(errors).length === 0 &&
      Object.values(formData).every(value => value !== null && value !== undefined && value !== '')
    )
  })

  // Function to validate a single field
  const validateField = (fieldName, value) => {
    const rules = validationRules[fieldName]
    if (!rules) return true

    for (const rule of rules) {
      const result = rule(value, formData)
      if (result !== true) {
        errors[fieldName] = result
        return false
      }
    }

    delete errors[fieldName]
    return true
  }

  // Function to validate entire form
  const validateForm = () => {
    let isValid = true
    Object.keys(formData).forEach(field => {
      if (!validateField(field, formData[field])) {
        isValid = false
      }
    })
    return isValid
  }

  // Function to set field value and validate
  const setField = (fieldName, value) => {
    formData[fieldName] = value
    isDirty.value = true
    validateField(fieldName, value)
  }

  // Function to set multiple fields
  const setFields = fields => {
    Object.keys(fields).forEach(field => {
      setField(field, fields[field])
    })
  }

  // Function to reset form
  const resetForm = () => {
    Object.keys(formData).forEach(field => {
      formData[field] = initialData[field] || ''
    })
    Object.keys(errors).forEach(field => {
      delete errors[field]
    })
    isDirty.value = false
    isSubmitting.value = false
  }

  // Function to clear errors
  const clearErrors = () => {
    Object.keys(errors).forEach(field => {
      delete errors[field]
    })
  }

  // Function to set error for a field
  const setError = (fieldName, message) => {
    errors[fieldName] = message
  }

  // Function to set multiple errors
  const setErrors = errorObject => {
    Object.keys(errorObject).forEach(field => {
      errors[field] = errorObject[field]
    })
  }

  return {
    formData,
    errors,
    isSubmitting,
    isDirty,
    isValid,
    validateField,
    validateForm,
    setField,
    setFields,
    resetForm,
    clearErrors,
    setError,
    setErrors
  }
}

// Common validation rules
export const validationRules = {
  required: value => {
    if (!value || value.toString().trim() === '') {
      return 'This field is required'
    }
    return true
  },

  email: value => {
    if (!value) return true // Allow empty if not required
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!emailRegex.test(value)) {
      return 'Please enter a valid email address'
    }
    return true
  },

  phone: value => {
    if (!value) return true // Allow empty if not required
    const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/
    if (!phoneRegex.test(value.replace(/[\s\-\(\)]/g, ''))) {
      return 'Please enter a valid phone number'
    }
    return true
  },

  minLength: min => value => {
    if (!value) return true
    if (value.toString().length < min) {
      return `Must be at least ${min} characters long`
    }
    return true
  },

  maxLength: max => value => {
    if (!value) return true
    if (value.toString().length > max) {
      return `Must be no more than ${max} characters long`
    }
    return true
  },

  pattern: (regex, message) => value => {
    if (!value) return true
    if (!regex.test(value)) {
      return message || 'Invalid format'
    }
    return true
  }
}
