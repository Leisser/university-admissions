<template>
  <div class="min-h-screen bg-gradient-to-br from-green-50 via-blue-50 to-purple-50 flex">
    <!-- Left Column - Branding -->
    <div class="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-green-600 to-blue-600 flex-col justify-center items-center text-white p-12">
      <div class="max-w-md text-center">
        <div class="mx-auto h-50 w-96 flex items-center justify-center mb-8">
          <img 
            src="/logo.png" 
            alt="UTAMU Logo" 
            class="h-50 w-96 object-contain filter brightness-0 invert"
          />
        </div>
        <h1 class="text-4xl font-bold mb-4">
          Uganda Technology And Management University
        </h1>
        <p class="text-xl text-green-100 mb-8">
          Student Portal
        </p>
      </div>
    </div>

    <!-- Right Column - Forgot Password Form -->
    <div class="w-full lg:w-1/2 flex items-center justify-center p-8">
      <div class="w-full max-w-md">
        <!-- Mobile Logo -->
        <div class="lg:hidden text-center mb-8">
          <div class="mx-auto h-64 w-64 flex items-center justify-center mb-4">
            <img 
              src="/logo.png" 
              alt="UTAMU Logo" 
              class="h-64 w-64 object-contain"
            />
          </div>
          <h2 class="text-2xl font-bold text-gray-900">Student Portal</h2>
        </div>

        <!-- Forgot Password Form -->
        <div class="bg-white rounded-2xl shadow-xl p-8 space-y-6">
          <div class="text-center mb-6">
            <h2 class="text-2xl font-bold text-gray-900">Reset Password</h2>
            <p class="text-gray-600 mt-2">Enter your email to receive a password reset link</p>
          </div>

          <form @submit.prevent="handleSubmit" class="space-y-4">
            <Input
              v-model="formData.email"
              label="Email Address"
              type="email"
              placeholder="Enter your email address"
              :error="errors.email"
              required
            />

            <Button
              type="submit"
              variant="primary"
              size="lg"
              :loading="loading"
              :disabled="loading"
              full-width
            >
              Send Reset Link
            </Button>
          </form>

          <!-- Success Message -->
          <Alert v-if="success" variant="success" title="Reset Link Sent">
            We've sent a password reset link to your email. Please check your inbox and follow the instructions.
          </Alert>

          <!-- Error Display -->
          <Alert v-if="error" variant="error" :title="error" dismissible @dismiss="clearError" />

          <!-- Back to Login -->
          <div class="mt-6 text-center">
            <router-link to="/login" class="text-sm text-primary-600 hover:text-primary-500">
              ← Back to Login
            </router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'
import Input from '@/components/ui/Input.vue'
import Button from '@/components/ui/Button.vue'
import Alert from '@/components/ui/Alert.vue'

export default {
  name: 'ForgotPassword',
  components: {
    Input,
    Button,
    Alert
  },
  setup() {
    const router = useRouter()
    const toast = useToast()

    // State
    const loading = ref(false)
    const error = ref('')
    const success = ref(false)
    const formData = reactive({
      email: ''
    })
    const errors = reactive({
      email: ''
    })

    // Clear error
    const clearError = () => {
      error.value = ''
    }

    // Validate form
    const validate = () => {
      let isValid = true
      errors.email = ''

      if (!formData.email) {
        errors.email = 'Email is required'
        isValid = false
      } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
        errors.email = 'Please enter a valid email address'
        isValid = false
      }

      return isValid
    }

    // Handle form submission
    const handleSubmit = async () => {
      if (!validate()) {
        return
      }

      loading.value = true
      error.value = ''
      success.value = false

      try {
        // TODO: Implement API call to send password reset email
        // For now, just show success message
        await new Promise(resolve => setTimeout(resolve, 1000))
        
        success.value = true
        toast.success('Password reset link sent successfully!')
        
        // Clear form
        formData.email = ''
      } catch (err) {
        error.value = err.response?.data?.message || 'Failed to send reset link. Please try again.'
        toast.error(error.value)
      } finally {
        loading.value = false
      }
    }

    return {
      formData,
      errors,
      loading,
      error,
      success,
      clearError,
      handleSubmit
    }
  }
}
</script>

