<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-cyan-50 flex">
    <!-- Left Column - Branding -->
    <div
      class="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-indigo-600 to-purple-700 flex-col justify-center items-center text-white p-12"
    >
      <div class="max-w-md text-center">
        <div class="mx-auto h-50 w-96 flex items-center justify-center mb-8">
          <img
            src="/logo.png"
            alt="UTAMU Logo"
            class="h50 w-96 object-contain filter brightness-0 invert"
          />
        </div>
        <h1 class="text-4xl font-bold mb-4">Uganda Technology And Management University</h1>
        <p class="text-xl text-indigo-100 mb-8">Administrative Dashboard</p>
        <div class="space-y-4 text-indigo-100">
          <div class="flex items-center justify-center space-x-3">
            <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
              />
            </svg>
            <span>Comprehensive University Management</span>
          </div>
          <div class="flex items-center justify-center space-x-3">
            <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"
              />
            </svg>
            <span>Secure & Reliable Platform</span>
          </div>
          <div class="flex items-center justify-center space-x-3">
            <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M13 10V3L4 14h7v7l9-11h-7z"
              />
            </svg>
            <span>Real-time Analytics & Reporting</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Right Column - Login Form -->
    <div class="w-full lg:w-1/2 flex items-center justify-center p-8">
      <div class="w-full max-w-md">
        <!-- Mobile Logo -->
        <div class="lg:hidden text-center mb-8">
          <div class="mx-auto h-64 w-64 flex items-center justify-center mb-4">
            <img src="/logo.png" alt="UTAMU Logo" class="h-64 w-64 object-contain" />
          </div>
          <h2 class="text-2xl font-bold text-gray-900">UTAMU Admin</h2>
        </div>

        <!-- Login Form -->
        <div class="bg-white rounded-2xl shadow-xl p-8 space-y-6">
          <div class="text-center mb-6">
            <h2 class="text-2xl font-bold text-gray-900">Welcome Back</h2>
            <p class="text-gray-600 mt-2">Sign in to your admin account</p>
          </div>

          <form @submit.prevent="handleSubmit" class="space-y-6">
            <!-- Login Method Selection -->
            <div class="space-y-4">
              <label class="block text-sm font-medium text-gray-700">Login Method</label>
              <div class="grid grid-cols-2 gap-3">
                <button
                  type="button"
                  @click="() => selectLoginMethod('email')"
                  :class="'px-4 py-2 rounded-xl font-medium transition-all duration-200'"
                  :style="
                    loginMethod === 'email'
                      ? 'background: linear-gradient(to right, #4f46e5, #7c3aed); color: white;'
                      : 'border: 2px solid #4f46e5; color: #4f46e5; background: white;'
                  "
                >
                  <svg
                    class="h-5 w-5 inline mr-2"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M3 8l7.89 4.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
                    />
                  </svg>
                  Email
                </button>
                <button
                  type="button"
                  @click="() => selectLoginMethod('phone')"
                  :class="'px-4 py-2 rounded-xl font-medium transition-all duration-200'"
                  :style="
                    loginMethod === 'phone'
                      ? 'background: linear-gradient(to right, #4f46e5, #7c3aed); color: white;'
                      : 'border: 2px solid #4f46e5; color: #4f46e5; background: white;'
                  "
                >
                  <svg
                    class="h-5 w-5 inline mr-2"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z"
                    />
                  </svg>
                  Phone
                </button>
              </div>
            </div>

            <!-- University Selection -->
            <Select
              v-model="formData.university_id"
              label="University Branch"
              placeholder="Select University"
              :options="universityOptions"
              :error="errors.university_id"
              required
            />

            <!-- University Selection Info -->
            <div
              v-if="formData.university_id"
              class="p-3 bg-indigo-50 rounded-lg border border-indigo-200"
            >
              <p class="text-sm text-indigo-800">
                <strong>Selected University:</strong>
                {{ universityOptions.find(u => u.value === formData.university_id)?.label }}
              </p>
            </div>

            <!-- Email/Phone Input -->
            <Input
              v-model="formData.identifier"
              :type="loginMethod === 'email' ? 'email' : 'tel'"
              :label="loginMethod === 'email' ? 'Email Address' : 'Phone Number'"
              :placeholder="
                loginMethod === 'email' ? 'Enter your email' : 'Enter your phone number'
              "
              :error="errors.identifier"
              required
            />

            <!-- Password Input -->
            <Input
              v-model="formData.password"
              type="password"
              label="Password"
              placeholder="Enter your password"
              :error="errors.password"
              required
            />

            <!-- Submit Button -->
            <Button
              type="submit"
              variant="primary"
              size="lg"
              :loading="isSubmitting"
              loading-text="Signing in..."
              :icon="'M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h7a3 3 0 013 3v1'"
              block
            >
              Sign In
            </Button>
          </form>

          <!-- Error Messages -->
          <div v-if="errorMessage" class="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p class="text-red-600 text-sm">{{ errorMessage }}</p>
          </div>

          <!-- Success Messages -->
          <div
            v-if="successMessage"
            class="mt-4 p-4 bg-green-50 border border-green-200 rounded-lg"
          >
            <p class="text-green-600 text-sm">{{ successMessage }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, reactive, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useForm, validationRules } from '@/composables/useForm'
import { useApi } from '@/composables/useApi'
import { useToast } from '@/composables/useToast'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import api from '@/services/api'

export default {
  name: 'Login',
  components: {
    Button,
    Input,
    Select
  },
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    const { success, error: showError } = useToast()

    // Simple reactive state - no complex composables for now
    const formData = reactive({
      loginMethod: 'email',
      university_id: '',
      identifier: '',
      password: ''
    })

    const errors = reactive({})
    const isSubmitting = ref(false)

    // API setup
    const { loading: loadingUniversities, error: universityError, get: apiGet } = useApi()

    // Reactive data
    const universityOptions = ref([])
    const errorMessage = ref('')
    const successMessage = ref('')

    // Computed - simple and direct
    const loginMethod = computed(() => {
      return formData.loginMethod
    })

    // Methods
    const selectLoginMethod = method => {
      formData.loginMethod = method
    }

    const fetchUniversities = async () => {
      try {
        const response = await apiGet('/universities/')
        universityOptions.value = response.data.results.map(university => ({
          value: university.id,
          label: university.name
        }))
      } catch (err) {
        console.error('Error fetching universities:', err)
      }
    }

    const handleSubmit = async () => {
      errorMessage.value = ''
      successMessage.value = ''

      isSubmitting.value = true

      try {
        const result = await authStore.login({
          login_method: formData.loginMethod,
          university_id: formData.university_id,
          identifier: formData.identifier,
          password: formData.password
        })

        if (result.success) {
          console.log('Login successful, result:', result)
          console.log('Auth store state after login:', {
            isAuthenticated: authStore.isAuthenticated,
            user: authStore.user,
            token: authStore.token
          })
          
          successMessage.value = result.message || 'Login successful! Redirecting...'
          success('Login successful!')

          // Store selected university information
          if (formData.university_id) {
            const selectedUniversity = universityOptions.value.find(
              u => u.value === formData.university_id
            )
            if (selectedUniversity) {
              localStorage.setItem('selected_university_id', formData.university_id)
              localStorage.setItem(
                'selected_university',
                JSON.stringify({
                  id: formData.university_id,
                  name: selectedUniversity.label
                })
              )
            }
          }

          // Wait for Vue to update reactive state, then navigate
          await nextTick()
          console.log('After nextTick, auth state:', {
            isAuthenticated: authStore.isAuthenticated,
            user: authStore.user,
            token: authStore.token
          })
          
          // Navigate to account-selection
          try {
            await router.push('/account-selection')
            console.log('Navigation to account-selection successful')
          } catch (err) {
            console.error('Navigation error:', err)
            // Fallback to window.location if router.push fails
            window.location.href = '/account-selection'
          }
        } else {
          errorMessage.value = result.error || 'Login failed. Please try again.'
          showError(errorMessage.value)
        }
      } catch (err) {
        console.error('Login error:', err)
        errorMessage.value = 'Login failed. Please check your credentials and try again.'
        showError(errorMessage.value)
      } finally {
        isSubmitting.value = false
      }
    }

    onMounted(() => {
      fetchUniversities()
    })

    return {
      formData,
      errors,
      isSubmitting,
      loginMethod,
      universityOptions,
      errorMessage,
      successMessage,
      selectLoginMethod,
      handleSubmit
    }
  }
}
</script>
