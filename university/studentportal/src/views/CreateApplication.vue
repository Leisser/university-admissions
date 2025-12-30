<template>

    <div class="max-w-4xl mx-auto space-y-6">
      <!-- Header -->
      <div class="text-center">
        <h1 class="text-3xl font-bold text-gray-900">Create New Application</h1>
        <p class="text-gray-600 mt-2">Fill out the form below to apply to your desired program</p>
      </div>

      <!-- Progress Steps -->
      <Card>
        <div class="p-6">
          <div class="flex items-center justify-between">
            <div
              v-for="(step, index) in steps"
              :key="step.id"
              class="flex items-center"
            >
              <div
                :class="[
                  'flex items-center justify-center w-8 h-8 rounded-full text-sm font-medium',
                  currentStep >= index
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-200 text-gray-600'
                ]"
              >
                {{ index + 1 }}
              </div>
              <span
                :class="[
                  'ml-2 text-sm font-medium',
                  currentStep >= index ? 'text-primary-600' : 'text-gray-500'
                ]"
              >
                {{ step.name }}
              </span>
              <ChevronRightIcon
                v-if="index < steps.length - 1"
                class="h-5 w-5 text-gray-400 mx-4"
              />
            </div>
          </div>
        </div>
      </Card>

      <!-- Form Steps -->
      <form @submit.prevent="handleSubmit">
        <!-- Step 1: Program Selection -->
        <Card v-if="currentStep === 0">
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Program Selection</h3>
            <p class="text-gray-600">Choose your desired program and intake</p>
          </div>
          <div class="card-body space-y-4">
            <Select
              v-model="formData.university_id"
              label="University Branch"
              placeholder="Select University Branch"
              :options="universityOptions"
              :error="errors.university_id"
              required
              @change="onUniversityChange"
            />
            
            <Select
              v-model="formData.program_id"
              label="Program"
              placeholder="Select Program"
              :options="programOptions"
              :error="errors.program_id"
              required
              @change="onProgramChange"
            />
            
            <Select
              v-model="formData.intake_id"
              label="Intake"
              placeholder="Select Intake"
              :options="intakeOptions"
              :error="errors.intake_id"
              required
            />

            <!-- Program Information -->
            <div v-if="selectedProgram" class="mt-6 p-4 bg-gray-50 rounded-lg">
              <h4 class="font-medium text-gray-900 mb-2">Program Information</h4>
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div>
                  <span class="font-medium text-gray-600">Duration:</span>
                  <span class="ml-2 text-gray-900">{{ selectedProgram.duration_years }} years</span>
                </div>
                <div>
                  <span class="font-medium text-gray-600">Degree Level:</span>
                  <span class="ml-2 text-gray-900">{{ selectedProgram.degree_level }}</span>
                </div>
                <div class="md:col-span-2">
                  <span class="font-medium text-gray-600">Description:</span>
                  <p class="mt-1 text-gray-900">{{ selectedProgram.description }}</p>
                </div>
              </div>
            </div>
          </div>
        </Card>

        <!-- Step 2: Personal Information -->
        <Card v-if="currentStep === 1">
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Personal Information</h3>
            <p class="text-gray-600">Provide your personal details</p>
          </div>
          <div class="card-body space-y-4">
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Input
                v-model="formData.first_name"
                label="First Name"
                placeholder="Enter first name"
                :error="errors.first_name"
                required
              />
              <Input
                v-model="formData.middle_name"
                label="Middle Name"
                placeholder="Enter middle name"
                :error="errors.middle_name"
              />
              <Input
                v-model="formData.last_name"
                label="Last Name"
                placeholder="Enter last name"
                :error="errors.last_name"
                required
              />
            </div>
            
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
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
            
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input
                v-model="formData.nationality"
                label="Nationality"
                placeholder="Enter nationality"
                :error="errors.nationality"
                required
              />
              <Input
                v-model="formData.national_id"
                label="National ID"
                placeholder="Enter national ID"
                :error="errors.national_id"
                required
              />
            </div>
            
            <Input
              v-model="formData.passport_number"
              label="Passport Number"
              placeholder="Enter passport number (if applicable)"
              :error="errors.passport_number"
            />
          </div>
        </Card>

        <!-- Step 3: Contact Information -->
        <Card v-if="currentStep === 2">
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Contact Information</h3>
            <p class="text-gray-600">Provide your contact details</p>
          </div>
          <div class="card-body space-y-4">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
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
                required
              />
            </div>
            
            <Input
              v-model="formData.address"
              label="Address"
              placeholder="Enter your address"
              :error="errors.address"
              required
            />
            
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Input
                v-model="formData.city"
                label="City"
                placeholder="Enter city"
                :error="errors.city"
                required
              />
              <Input
                v-model="formData.state"
                label="State/Region"
                placeholder="Enter state or region"
                :error="errors.state"
                required
              />
              <Input
                v-model="formData.country"
                label="Country"
                placeholder="Enter country"
                :error="errors.country"
                required
              />
            </div>
            
            <Input
              v-model="formData.postal_code"
              label="Postal Code"
              placeholder="Enter postal code"
              :error="errors.postal_code"
            />
          </div>
        </Card>

        <!-- Step 4: Guardian Information -->
        <Card v-if="currentStep === 3">
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Guardian Information</h3>
            <p class="text-gray-600">Provide your guardian or parent details</p>
          </div>
          <div class="card-body space-y-4">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input
                v-model="formData.guardian_name"
                label="Guardian Name"
                placeholder="Enter guardian full name"
                :error="errors.guardian_name"
                required
              />
              <Select
                v-model="formData.guardian_relationship"
                label="Relationship"
                placeholder="Select Relationship"
                :options="relationshipOptions"
                :error="errors.guardian_relationship"
                required
              />
            </div>
            
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input
                v-model="formData.guardian_email"
                type="email"
                label="Guardian Email"
                placeholder="Enter guardian email"
                :error="errors.guardian_email"
                required
              />
              <Input
                v-model="formData.guardian_phone"
                type="tel"
                label="Guardian Phone"
                placeholder="Enter guardian phone"
                :error="errors.guardian_phone"
                required
              />
            </div>
            
            <Input
              v-model="formData.guardian_address"
              label="Guardian Address"
              placeholder="Enter guardian address"
              :error="errors.guardian_address"
              required
            />
            
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input
                v-model="formData.guardian_occupation"
                label="Occupation"
                placeholder="Enter occupation"
                :error="errors.guardian_occupation"
              />
              <Input
                v-model="formData.guardian_employer"
                label="Employer"
                placeholder="Enter employer name"
                :error="errors.guardian_employer"
              />
            </div>
          </div>
        </Card>

        <!-- Step 5: Review and Submit -->
        <Card v-if="currentStep === 4">
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Review Application</h3>
            <p class="text-gray-600">Review your application before submitting</p>
          </div>
          <div class="card-body">
            <div class="space-y-6">
              <!-- Program Information -->
              <div>
                <h4 class="font-medium text-gray-900 mb-3">Program Information</h4>
                <div class="bg-gray-50 p-4 rounded-lg">
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                    <div>
                      <span class="font-medium text-gray-600">University:</span>
                      <span class="ml-2 text-gray-900">{{ getUniversityName(formData.university_id) }}</span>
                    </div>
                    <div>
                      <span class="font-medium text-gray-600">Program:</span>
                      <span class="ml-2 text-gray-900">{{ getProgramName(formData.program_id) }}</span>
                    </div>
                    <div>
                      <span class="font-medium text-gray-600">Intake:</span>
                      <span class="ml-2 text-gray-900">{{ getIntakeName(formData.intake_id) }}</span>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Personal Information -->
              <div>
                <h4 class="font-medium text-gray-900 mb-3">Personal Information</h4>
                <div class="bg-gray-50 p-4 rounded-lg">
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                    <div>
                      <span class="font-medium text-gray-600">Name:</span>
                      <span class="ml-2 text-gray-900">{{ formData.first_name }} {{ formData.middle_name }} {{ formData.last_name }}</span>
                    </div>
                    <div>
                      <span class="font-medium text-gray-600">Date of Birth:</span>
                      <span class="ml-2 text-gray-900">{{ formatDate(formData.date_of_birth) }}</span>
                    </div>
                    <div>
                      <span class="font-medium text-gray-600">Gender:</span>
                      <span class="ml-2 text-gray-900">{{ formData.gender }}</span>
                    </div>
                    <div>
                      <span class="font-medium text-gray-600">Nationality:</span>
                      <span class="ml-2 text-gray-900">{{ formData.nationality }}</span>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Contact Information -->
              <div>
                <h4 class="font-medium text-gray-900 mb-3">Contact Information</h4>
                <div class="bg-gray-50 p-4 rounded-lg">
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                    <div>
                      <span class="font-medium text-gray-600">Email:</span>
                      <span class="ml-2 text-gray-900">{{ formData.email }}</span>
                    </div>
                    <div>
                      <span class="font-medium text-gray-600">Phone:</span>
                      <span class="ml-2 text-gray-900">{{ formData.phone_number }}</span>
                    </div>
                    <div class="md:col-span-2">
                      <span class="font-medium text-gray-600">Address:</span>
                      <span class="ml-2 text-gray-900">{{ formData.address }}, {{ formData.city }}, {{ formData.country }}</span>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Terms and Conditions -->
              <div class="border-t border-gray-200 pt-4">
                <div class="flex items-start">
                  <input
                    v-model="formData.accept_terms"
                    type="checkbox"
                    class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded mt-1"
                    required
                  />
                  <label class="ml-2 text-sm text-gray-600">
                    I confirm that all information provided is accurate and I agree to the 
                    <a href="#" class="text-primary-600 hover:text-primary-500">Terms of Service</a>
                    and 
                    <a href="#" class="text-primary-600 hover:text-primary-500">Privacy Policy</a>
                  </label>
                </div>
                <div v-if="errors.accept_terms" class="text-sm text-error-600 mt-1">
                  {{ errors.accept_terms }}
                </div>
              </div>
            </div>
          </div>
        </Card>

        <!-- Navigation Buttons -->
        <div class="flex justify-between">
          <Button
            v-if="currentStep > 0"
            type="button"
            variant="secondary"
            @click="currentStep--"
          >
            Previous
          </Button>
          <div v-else></div>
          
          <Button
            v-if="currentStep < steps.length - 1"
            type="button"
            variant="primary"
            @click="nextStep"
          >
            Next
          </Button>
          <Button
            v-else
            type="submit"
            variant="primary"
            :loading="loading"
            :disabled="loading"
          >
            Create Application
          </Button>
        </div>
      </form>
    </div>

</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'
import { ChevronRightIcon } from '@heroicons/vue/24/outline'
import { useAuthStore } from '@/stores/auth'

import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import { applicationsAPI, universitiesAPI } from '@/services/api'

export default {
  name: 'CreateApplication',
  components: {
    ChevronRightIcon,
    Card,
    Button,
    Input,
    Select
  },
  setup() {
    const router = useRouter()
    const toast = useToast()
    const authStore = useAuthStore()

    // State
    const currentStep = ref(0)
    const loading = ref(false)
    const universityOptions = ref([])
    const programOptions = ref([])
    const intakeOptions = ref([])
    const selectedProgram = ref(null)

    // Form steps
    const steps = [
      { id: 'program', name: 'Program Selection' },
      { id: 'personal', name: 'Personal Info' },
      { id: 'contact', name: 'Contact Info' },
      { id: 'guardian', name: 'Guardian Info' },
      { id: 'review', name: 'Review & Submit' }
    ]

    // Options
    const genderOptions = [
      { value: 'male', label: 'Male' },
      { value: 'female', label: 'Female' },
      { value: 'other', label: 'Other' }
    ]

    const relationshipOptions = [
      { value: 'father', label: 'Father' },
      { value: 'mother', label: 'Mother' },
      { value: 'guardian', label: 'Guardian' },
      { value: 'spouse', label: 'Spouse' },
      { value: 'sibling', label: 'Sibling' },
      { value: 'other', label: 'Other' }
    ]

    // Form data
    const formData = reactive({
      // Program Selection
      university_id: '',
      program_id: '',
      intake_id: '',
      
      // Personal Information
      first_name: '',
      middle_name: '',
      last_name: '',
      date_of_birth: '',
      gender: '',
      nationality: '',
      national_id: '',
      passport_number: '',
      
      // Contact Information
      email: '',
      phone_number: '',
      address: '',
      city: '',
      state: '',
      country: '',
      postal_code: '',
      
      // Guardian Information
      guardian_name: '',
      guardian_relationship: '',
      guardian_email: '',
      guardian_phone: '',
      guardian_address: '',
      guardian_occupation: '',
      guardian_employer: '',
      
      // Terms
      accept_terms: false
    })

    const errors = reactive({})

    // Methods
    const prefillUserData = () => {
      // Prefill form with user information from auth store
      if (authStore.user) {
        formData.first_name = authStore.user.first_name || ''
        formData.last_name = authStore.user.last_name || ''
        formData.email = authStore.user.email || ''
        formData.phone_number = authStore.user.phone_number || ''
        
        // Set default values for common fields
        formData.nationality = formData.nationality || 'Ugandan'
        formData.country = formData.country || 'Uganda'
        formData.city = formData.city || 'Kampala'
        formData.state = formData.state || 'Central Region'
        formData.postal_code = formData.postal_code || '256'
      }
      
      // Prefill university if user has an active account
      if (authStore.activeAccount?.university?.id) {
        formData.university_id = authStore.activeAccount.university.id
        // Fetch programs for the user's university
        fetchPrograms(authStore.activeAccount.university.id)
      }
    }

    const fetchUniversities = async () => {
      try {
        const response = await universitiesAPI.getAll()
        universityOptions.value = (response.data.results || response.data || []).map(uni => ({
          value: uni.id,
          label: uni.name
        }))
      } catch (error) {
        console.error('Failed to fetch universities:', error)
      }
    }

    const fetchPrograms = async (universityId) => {
      try {
        const response = await universitiesAPI.getPrograms(universityId)
        programOptions.value = (response.data.results || response.data || []).map(program => ({
          value: program.id,
          label: program.name
        }))
      } catch (error) {
        console.error('Failed to fetch programs:', error)
      }
    }

    const fetchIntakes = async (programId) => {
      try {
        const response = await universitiesAPI.getIntakes(programId)
        intakeOptions.value = (response.data.results || response.data || []).map(intake => ({
          value: intake.id,
          label: intake.name
        }))
      } catch (error) {
        console.error('Failed to fetch intakes:', error)
      }
    }

    const onUniversityChange = () => {
      formData.program_id = ''
      formData.intake_id = ''
      programOptions.value = []
      intakeOptions.value = []
      if (formData.university_id) {
        fetchPrograms(formData.university_id)
      }
    }

    const onProgramChange = () => {
      formData.intake_id = ''
      intakeOptions.value = []
      if (formData.program_id) {
        fetchIntakes(formData.program_id)
        // Set selected program for display
        selectedProgram.value = {
          duration_years: 4,
          degree_level: 'Bachelor',
          description: 'A comprehensive program covering computer science fundamentals and practical applications.'
        }
      }
    }

    const nextStep = () => {
      if (validateCurrentStep()) {
        currentStep.value++
      }
    }

    const validateCurrentStep = () => {
      clearErrors()
      let isValid = true

      switch (currentStep.value) {
        case 0: // Program Selection
          if (!formData.university_id) {
            errors.university_id = 'University is required'
            isValid = false
          }
          if (!formData.program_id) {
            errors.program_id = 'Program is required'
            isValid = false
          }
          if (!formData.intake_id) {
            errors.intake_id = 'Intake is required'
            isValid = false
          }
          break
        case 1: // Personal Information
          if (!formData.first_name) {
            errors.first_name = 'First name is required'
            isValid = false
          }
          if (!formData.last_name) {
            errors.last_name = 'Last name is required'
            isValid = false
          }
          if (!formData.date_of_birth) {
            errors.date_of_birth = 'Date of birth is required'
            isValid = false
          }
          if (!formData.gender) {
            errors.gender = 'Gender is required'
            isValid = false
          }
          if (!formData.nationality) {
            errors.nationality = 'Nationality is required'
            isValid = false
          }
          if (!formData.national_id) {
            errors.national_id = 'National ID is required'
            isValid = false
          }
          break
        case 2: // Contact Information
          if (!formData.email) {
            errors.email = 'Email is required'
            isValid = false
          }
          if (!formData.phone_number) {
            errors.phone_number = 'Phone number is required'
            isValid = false
          }
          if (!formData.address) {
            errors.address = 'Address is required'
            isValid = false
          }
          if (!formData.city) {
            errors.city = 'City is required'
            isValid = false
          }
          if (!formData.country) {
            errors.country = 'Country is required'
            isValid = false
          }
          break
        case 3: // Guardian Information
          if (!formData.guardian_name) {
            errors.guardian_name = 'Guardian name is required'
            isValid = false
          }
          if (!formData.guardian_relationship) {
            errors.guardian_relationship = 'Relationship is required'
            isValid = false
          }
          if (!formData.guardian_email) {
            errors.guardian_email = 'Guardian email is required'
            isValid = false
          }
          if (!formData.guardian_phone) {
            errors.guardian_phone = 'Guardian phone is required'
            isValid = false
          }
          break
        case 4: // Review
          if (!formData.accept_terms) {
            errors.accept_terms = 'You must accept the terms and conditions'
            isValid = false
          }
          break
      }

      return isValid
    }

    const handleSubmit = async () => {
      if (!validateCurrentStep()) {
        return
      }

      loading.value = true
      clearErrors()

      try {
        // Structure the data according to the backend expectations
        const applicationData = {
          university_id: formData.university_id,
          program_id: formData.program_id,
          intake_id: formData.intake_id,
          preferred_program_id: formData.program_id,
          first_name: formData.first_name,
          middle_name: formData.middle_name,
          last_name: formData.last_name,
          date_of_birth: formData.date_of_birth,
          gender: formData.gender,
          nationality: formData.nationality,
          national_id: formData.national_id,
          passport_number: formData.passport_number,
          phone_number: formData.phone_number,
          email: formData.email,
          address: formData.address,
          city: formData.city,
          state: formData.state,
          country: formData.country,
          postal_code: formData.postal_code,
          guardian_data: {
            full_name: formData.guardian_name,
            relationship: formData.guardian_relationship,
            email: formData.guardian_email,
            phone_number: formData.guardian_phone,
            address: formData.guardian_address,
            occupation: formData.guardian_occupation,
            employer: formData.guardian_employer
          }
        }

        const result = await applicationsAPI.create(applicationData)
        
        if (result.status === 201) {
          toast.success('Application created successfully!')
          router.push('/applications')
        }
      } catch (error) {
        console.error('Failed to create application:', error)
        console.error('Error details:', error.response?.data)
        toast.error('Failed to create application')
      } finally {
        loading.value = false
      }
    }

    const clearErrors = () => {
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const getUniversityName = (id) => {
      const university = universityOptions.value.find(u => u.value === id)
      return university?.label || ''
    }

    const getProgramName = (id) => {
      const program = programOptions.value.find(p => p.value === id)
      return program?.label || ''
    }

    const getIntakeName = (id) => {
      const intake = intakeOptions.value.find(i => i.value === id)
      return intake?.label || ''
    }

    const formatDate = (date) => {
      return new Date(date).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    }

    onMounted(() => {
      fetchUniversities()
      prefillUserData()
    })

    return {
      currentStep,
      loading,
      steps,
      universityOptions,
      programOptions,
      intakeOptions,
      selectedProgram,
      genderOptions,
      relationshipOptions,
      formData,
      errors,
      onUniversityChange,
      onProgramChange,
      nextStep,
      handleSubmit,
      prefillUserData,
      getUniversityName,
      getProgramName,
      getIntakeName,
      formatDate
    }
  }
}
</script>
