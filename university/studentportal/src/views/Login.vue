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
        <div class="space-y-4 text-green-100">
          <div class="flex items-center justify-center space-x-3">
            <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
            </svg>
            <span>Access Your Academic Records</span>
          </div>
          <div class="flex items-center justify-center space-x-3">
            <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <span>Submit Applications & Documents</span>
          </div>
          <div class="flex items-center justify-center space-x-3">
            <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
            </svg>
            <span>Track Application Progress</span>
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
            <img 
              src="/logo.png" 
              alt="UTAMU Logo" 
              class="h-64 w-64 object-contain"
            />
          </div>
          <h2 class="text-2xl font-bold text-gray-900">Student Portal</h2>
        </div>

        <!-- Login Form -->
        <div class="bg-white rounded-2xl shadow-xl p-8 space-y-6">
          <div class="text-center mb-6">
            <h2 class="text-2xl font-bold text-gray-900">Welcome Back</h2>
            <p class="text-gray-600 mt-2">Sign in to your student account</p>
          </div>
          
          <!-- Login Method Tabs -->
          <div class="mb-6">
            <div class="flex space-x-1 bg-gray-100 p-1 rounded-lg">
              <button
                v-for="method in loginMethods"
                :key="method.id"
                :class="[
                  'flex-1 py-2 px-3 text-sm font-medium rounded-md transition-colors duration-200',
                  currentMethod === method.id
                    ? 'bg-white text-primary-600 shadow-sm'
                    : 'text-gray-500 hover:text-gray-700'
                ]"
                @click="currentMethod = method.id"
              >
                <component :is="method.icon" class="h-4 w-4 inline mr-2" />
                {{ method.name }}
              </button>
            </div>
          </div>

          <!-- Email/Phone + Password Login -->
          <form v-if="currentMethod === 'email_password'" @submit.prevent="handleEmailPasswordLogin" class="space-y-4">
            <div class="space-y-2">
              <label class="block text-sm font-medium text-gray-700">
                University Branch <span class="text-red-500">*</span>
              </label>
              <div class="relative">
                <select
                  v-model="loginData.university_id"
                  :class="[
                    'w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent transition-all duration-200 appearance-none cursor-pointer',
                    errors.university_id ? 'border-red-500 bg-red-50' : 'border-gray-300 bg-white hover:border-gray-400',
                    loginData.university_id ? 'text-gray-900 font-medium' : 'text-gray-500'
                  ]"
                  required
                >
                  <option value="" disabled class="text-gray-500">Select University Branch</option>
                  <option
                    v-for="option in universityOptions"
                    :key="option.value"
                    :value="option.value"
                    class="text-gray-900"
                  >
                    {{ option.label }}
                  </option>
                </select>
                <div class="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none">
                  <ChevronDownIcon class="h-5 w-5 text-gray-400" />
                </div>
              </div>
              <p v-if="errors.university_id" class="text-red-500 text-sm">{{ errors.university_id }}</p>
              <div v-if="loginData.university_id" class="mt-2 p-3 bg-green-50 rounded-lg border border-green-200">
                <p class="text-sm text-green-800">
                  <strong>Selected Branch:</strong> {{ universityOptions.find(u => u.value === loginData.university_id)?.label }}
                </p>
              </div>
            </div>
            
            <Input
              v-model="loginData.identifier"
              label="Email or Phone"
              placeholder="Enter email or phone number"
              :error="errors.identifier"
              required
            />
            
            <Input
              v-model="loginData.password"
              type="password"
              label="Password"
              placeholder="Enter password"
              :error="errors.password"
              show-password-toggle
              required
            />
            
            <div class="flex items-center justify-between">
              <label class="flex items-center">
                <input
                  v-model="loginData.remember"
                  type="checkbox"
                  class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                />
                <span class="ml-2 text-sm text-gray-600">Remember me</span>
              </label>
              <router-link to="/forgot-password" class="text-sm text-primary-600 hover:text-primary-500">
                Forgot password?
              </router-link>
            </div>
            
            <Button
              type="submit"
              variant="primary"
              size="lg"
              :loading="loading"
              :disabled="loading"
              full-width
            >
              Sign In
            </Button>
          </form>

          <!-- Student ID + Token Login -->
          <div v-if="currentMethod === 'student_id'">
            <!-- Step 1: Initiate Login -->
            <form v-if="!tokenSent" @submit.prevent="handleStudentIdInitiate" class="space-y-4">
              <div class="space-y-2">
                <label class="block text-sm font-medium text-gray-700">
                  University Branch <span class="text-red-500">*</span>
                </label>
                <div class="relative">
                  <select
                    v-model="studentIdData.university_id"
                    :class="[
                      'w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent transition-all duration-200 appearance-none cursor-pointer',
                      errors.university_id ? 'border-red-500 bg-red-50' : 'border-gray-300 bg-white hover:border-gray-400',
                      studentIdData.university_id ? 'text-gray-900 font-medium' : 'text-gray-500'
                    ]"
                    required
                  >
                    <option value="" disabled class="text-gray-500">Select University Branch</option>
                    <option
                      v-for="option in universityOptions"
                      :key="option.value"
                      :value="option.value"
                      class="text-gray-900"
                    >
                      {{ option.label }}
                    </option>
                  </select>
                  <div class="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none">
                    <ChevronDownIcon class="h-5 w-5 text-gray-400" />
                  </div>
                </div>
                <p v-if="errors.university_id" class="text-red-500 text-sm">{{ errors.university_id }}</p>
                <div v-if="studentIdData.university_id" class="mt-2 p-3 bg-green-50 rounded-lg border border-green-200">
                  <p class="text-sm text-green-800">
                    <strong>Selected Branch:</strong> {{ universityOptions.find(u => u.value === studentIdData.university_id)?.label }}
                  </p>
                </div>
              </div>
              
              <Input
                v-model="studentIdData.student_id"
                label="Student ID"
                placeholder="Enter your student ID"
                :error="errors.student_id"
                required
              />
              
              <Select
                v-model="studentIdData.preferred_method"
                label="Send token via"
                :options="tokenMethods"
                :error="errors.preferred_method"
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
                Send Token
              </Button>
            </form>

            <!-- Step 2: Enter Token -->
            <form v-else @submit.prevent="handleStudentIdComplete" class="space-y-4">
              <Alert variant="info" title="Token Sent">
                We've sent a 6-digit token to your {{ studentIdData.preferred_method }}. 
                Please check and enter it below.
              </Alert>
              
              <Input
                v-model="tokenData.token"
                label="Enter Token"
                placeholder="Enter 6-digit token"
                :error="errors.token"
                maxlength="6"
                required
              />
              
              <div class="flex space-x-3">
                <Button
                  type="button"
                  variant="secondary"
                  @click="tokenSent = false"
                  full-width
                >
                  Back
                </Button>
                <Button
                  type="submit"
                  variant="primary"
                  :loading="loading"
                  :disabled="loading"
                  full-width
                >
                  Verify Token
                </Button>
              </div>
            </form>
          </div>

          <!-- Error Display -->
          <Alert v-if="error" variant="error" :title="error" dismissible @dismiss="clearError" />

          <!-- Register Link -->
          <div class="mt-6 text-center">
            <p class="text-sm text-gray-600">
              Don't have an account?
              <router-link to="/register" class="font-medium text-green-600 hover:text-green-500">
                Sign up here
              </router-link>
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useToast } from 'vue-toastification'
import { 
  AcademicCapIcon, 
  EnvelopeIcon, 
  PhoneIcon, 
  IdentificationIcon,
  ChevronDownIcon
} from '@heroicons/vue/24/outline'

import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Alert from '@/components/ui/Alert.vue'

export default {
  name: 'Login',
  components: {
    AcademicCapIcon,
    EnvelopeIcon,
    PhoneIcon,
    IdentificationIcon,
    ChevronDownIcon,
    Card,
    Button,
    Input,
    Select,
    Alert
  },
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    const toast = useToast()

    // State
    const currentMethod = ref('email_password')
    const tokenSent = ref(false)
    const loading = ref(false)
    const error = ref('')
    const universityOptions = ref([])

    // Login methods
    const loginMethods = [
      { id: 'email_password', name: 'Email/Phone', icon: EnvelopeIcon },
      { id: 'student_id', name: 'Student ID', icon: IdentificationIcon }
    ]

    // Token methods
    const tokenMethods = [
      { value: 'email', label: 'Email' },
      { value: 'phone', label: 'Phone' }
    ]

    // Form data
    const loginData = reactive({
      university_id: '',
      identifier: '',
      password: '',
      remember: false
    })

    const studentIdData = reactive({
      university_id: '',
      student_id: '',
      preferred_method: 'email'
    })

    const tokenData = reactive({
      token: ''
    })

    const errors = reactive({})

    // Methods
    const fetchUniversities = async () => {
      try {
        const universities = await authStore.fetchUniversities()
        universityOptions.value = universities.map(uni => ({
          value: uni.id,
          label: uni.name
        }))
      } catch (err) {
        console.error('Failed to fetch universities:', err)
      }
    }

    const handleEmailPasswordLogin = async () => {
      loading.value = true
      clearErrors()

      try {
        const result = await authStore.login(loginData)
        
        if (result.success) {
          toast.success('Login successful!')
          router.push('/dashboard')
        } else {
          error.value = result.error
        }
      } catch (err) {
        error.value = 'Login failed. Please try again.'
      } finally {
        loading.value = false
      }
    }

    const handleStudentIdInitiate = async () => {
      loading.value = true
      clearErrors()

      try {
        const result = await authStore.initiateStudentIdLogin(
          studentIdData.student_id,
          studentIdData.university_id,
          studentIdData.preferred_method
        )
        
        if (result.success) {
          tokenSent.value = true
          toast.success('Token sent successfully!')
        } else {
          error.value = result.error
        }
      } catch (err) {
        error.value = 'Failed to send token. Please try again.'
      } finally {
        loading.value = false
      }
    }

    const handleStudentIdComplete = async () => {
      loading.value = true
      clearErrors()

      try {
        const result = await authStore.completeStudentIdLogin(
          studentIdData.student_id,
          tokenData.token,
          studentIdData.university_id
        )
        
        if (result.success) {
          toast.success('Login successful!')
          router.push('/dashboard')
        } else {
          error.value = result.error
        }
      } catch (err) {
        error.value = 'Token verification failed. Please try again.'
      } finally {
        loading.value = false
      }
    }

    const clearError = () => {
      error.value = ''
    }

    const clearErrors = () => {
      Object.keys(errors).forEach(key => delete errors[key])
      error.value = ''
    }

    onMounted(() => {
      fetchUniversities()
    })

    return {
      currentMethod,
      tokenSent,
      loading,
      error,
      universityOptions,
      loginMethods,
      tokenMethods,
      loginData,
      studentIdData,
      tokenData,
      errors,
      handleEmailPasswordLogin,
      handleStudentIdInitiate,
      handleStudentIdComplete,
      clearError
    }
  }
}
</script>
