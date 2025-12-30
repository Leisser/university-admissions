<template>
  <div class="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100 flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
    <div class="max-w-md w-full space-y-8">
      <!-- Header -->
      <div class="text-center">
        <div class="mx-auto h-16 w-16 bg-primary-600 rounded-full flex items-center justify-center">
          <AcademicCapIcon class="h-8 w-8 text-white" />
        </div>
        <h2 class="mt-6 text-3xl font-bold text-gray-900">
          Create Account
        </h2>
        <p class="mt-2 text-sm text-gray-600">
          Join our university community
        </p>
      </div>

      <!-- Registration Form -->
      <Card class="shadow-xl">
        <div class="p-6">
          <form @submit.prevent="handleRegister" class="space-y-4">
            <!-- Personal Information -->
            <div class="grid grid-cols-2 gap-4">
              <Input
                v-model="formData.first_name"
                label="First Name"
                placeholder="Enter first name"
                :error="errors.first_name"
                required
              />
              
              <Input
                v-model="formData.last_name"
                label="Last Name"
                placeholder="Enter last name"
                :error="errors.last_name"
                required
              />
            </div>
            
            <Input
              v-model="formData.email"
              type="email"
              label="Email Address"
              placeholder="Enter email address"
              :error="errors.email"
              required
            />
            
            <Input
              v-model="formData.phone_number"
              type="tel"
              label="Phone Number"
              placeholder="Enter phone number"
              :error="errors.phone_number"
            />
            
            <Select
              v-model="formData.university_id"
              label="University Branch"
              placeholder="Select University Branch"
              :options="universityOptions"
              :error="errors.university_id"
              required
            />
            
            <div class="grid grid-cols-2 gap-4">
              <Input
                v-model="formData.date_of_birth"
                type="date"
                label="Date of Birth"
                :error="errors.date_of_birth"
                required
              />
              
              <Select
                v-model="formData.gender"
                label="Gender"
                placeholder="Select Gender"
                :options="genderOptions"
                :error="errors.gender"
                required
              />
            </div>
            
            <Input
              v-model="formData.nationality"
              label="Nationality"
              placeholder="Enter nationality"
              :error="errors.nationality"
            />
            
            <Input
              v-model="formData.national_id"
              label="National ID"
              placeholder="Enter national ID"
              :error="errors.national_id"
            />

            <!-- Password Section -->
            <div class="border-t border-gray-200 pt-4">
              <h3 class="text-lg font-medium text-gray-900 mb-4">Security</h3>
              
              <Input
                v-model="formData.password"
                type="password"
                label="Password"
                placeholder="Create a strong password"
                :error="errors.password"
                show-password-toggle
                required
              />
              
              <Input
                v-model="formData.confirm_password"
                type="password"
                label="Confirm Password"
                placeholder="Confirm your password"
                :error="errors.confirm_password"
                show-password-toggle
                required
              />
            </div>

            <!-- Terms and Conditions -->
            <div class="flex items-start">
              <input
                v-model="formData.accept_terms"
                type="checkbox"
                class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded mt-1"
                required
              />
              <label class="ml-2 text-sm text-gray-600">
                I agree to the 
                <a href="#" class="text-primary-600 hover:text-primary-500">Terms of Service</a>
                and 
                <a href="#" class="text-primary-600 hover:text-primary-500">Privacy Policy</a>
              </label>
            </div>
            
            <div v-if="errors.accept_terms" class="text-sm text-error-600">
              {{ errors.accept_terms }}
            </div>

            <!-- Error Display -->
            <Alert v-if="error" variant="error" :title="error" dismissible @dismiss="clearError" />

            <!-- Submit Button -->
            <Button
              type="submit"
              variant="primary"
              size="lg"
              :loading="loading"
              :disabled="loading"
              full-width
            >
              Create Account
            </Button>
          </form>

          <!-- Login Link -->
          <div class="mt-6 text-center">
            <p class="text-sm text-gray-600">
              Already have an account?
              <router-link to="/login" class="font-medium text-primary-600 hover:text-primary-500">
                Sign in here
              </router-link>
            </p>
          </div>
        </div>
      </Card>
    </div>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useToast } from 'vue-toastification'
import { AcademicCapIcon } from '@heroicons/vue/24/outline'

import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Alert from '@/components/ui/Alert.vue'

export default {
  name: 'Register',
  components: {
    AcademicCapIcon,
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
    const loading = ref(false)
    const error = ref('')
    const universityOptions = ref([])

    // Gender options
    const genderOptions = [
      { value: 'male', label: 'Male' },
      { value: 'female', label: 'Female' },
      { value: 'other', label: 'Other' }
    ]

    // Form data
    const formData = reactive({
      first_name: '',
      last_name: '',
      email: '',
      phone_number: '',
      university_id: '',
      date_of_birth: '',
      gender: '',
      nationality: '',
      national_id: '',
      password: '',
      confirm_password: '',
      accept_terms: false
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

    const validateForm = () => {
      clearErrors()
      let isValid = true

      // Password validation
      if (formData.password !== formData.confirm_password) {
        errors.confirm_password = 'Passwords do not match'
        isValid = false
      }

      if (formData.password.length < 8) {
        errors.password = 'Password must be at least 8 characters long'
        isValid = false
      }

      // Terms validation
      if (!formData.accept_terms) {
        errors.accept_terms = 'You must accept the terms and conditions'
        isValid = false
      }

      return isValid
    }

    const handleRegister = async () => {
      if (!validateForm()) {
        return
      }

      loading.value = true
      clearError()

      try {
        const result = await authStore.register(formData)
        
        if (result.success) {
          toast.success('Account created successfully!')
          router.push('/dashboard')
        } else {
          error.value = result.error
        }
      } catch (err) {
        error.value = 'Registration failed. Please try again.'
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
      loading,
      error,
      universityOptions,
      genderOptions,
      formData,
      errors,
      handleRegister,
      clearError
    }
  }
}
</script>
