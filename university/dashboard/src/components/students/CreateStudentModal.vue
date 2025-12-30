<template>
  <Modal
    :is-open="show"
    :title="editingStudent ? 'Edit Student' : 'Add New Student'"
    size="lg"
    @close="$emit('close')"
  >
    <form @submit.prevent="handleSubmit" class="space-y-6">
      <!-- Personal Information -->
      <div class="space-y-4">
        <h3 class="text-lg font-medium text-gray-900">Personal Information</h3>
        
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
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
        
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.email"
            type="email"
            label="Email"
            placeholder="Enter email address"
            :error="errors.email"
            required
          />
          
          <Input
            v-model="formData.phone_number"
            label="Phone Number"
            placeholder="Enter phone number"
            :error="errors.phone_number"
          />
        </div>
        
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Input
            v-model="formData.date_of_birth"
            type="date"
            label="Date of Birth"
            :error="errors.date_of_birth"
          />
          
          <Select
            v-model="formData.gender"
            label="Gender"
            :options="genderOptions"
            placeholder="Select gender"
            :error="errors.gender"
          />
          
          <Input
            v-model="formData.nationality"
            label="Nationality"
            placeholder="Enter nationality"
            :error="errors.nationality"
          />
        </div>
        
        <Input
          v-model="formData.address"
          label="Address"
          placeholder="Enter address"
          :error="errors.address"
        />
      </div>

      <!-- Academic Information -->
      <div class="space-y-4">
        <h3 class="text-lg font-medium text-gray-900">Academic Information</h3>
        
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Select
            v-model="formData.university"
            label="University"
            :options="universityOptions"
            placeholder="Select university"
            :error="errors.university"
            required
          />
          
          <Select
            v-model="formData.program"
            label="Program"
            :options="programOptions"
            placeholder="Select program"
            :error="errors.program"
            required
          />
        </div>
        
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Select
            v-model="formData.intake"
            label="Intake"
            :options="intakeOptions"
            placeholder="Select intake"
            :error="errors.intake"
            required
          />
          
          <Select
            v-model="formData.status"
            label="Status"
            :options="statusOptions"
            placeholder="Select status"
            :error="errors.status"
            required
          />
        </div>
        
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.current_year"
            type="number"
            label="Current Year"
            placeholder="1"
            :error="errors.current_year"
            min="1"
            max="5"
          />
          
          <Input
            v-model="formData.current_semester"
            type="number"
            label="Current Semester"
            placeholder="1"
            :error="errors.current_semester"
            min="1"
            max="3"
          />
        </div>
      </div>

      <!-- Emergency Contact -->
      <div class="space-y-4">
        <h3 class="text-lg font-medium text-gray-900">Emergency Contact</h3>
        
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.emergency_contact_name"
            label="Emergency Contact Name"
            placeholder="Enter emergency contact name"
            :error="errors.emergency_contact_name"
          />
          
          <Input
            v-model="formData.emergency_contact_phone"
            label="Emergency Contact Phone"
            placeholder="Enter emergency contact phone"
            :error="errors.emergency_contact_phone"
          />
        </div>
      </div>

      <!-- Form Actions -->
      <div class="flex justify-end space-x-3 pt-6 border-t border-gray-200">
        <Button variant="secondary" @click="$emit('close')" type="button">
          Cancel
        </Button>
        <Button type="submit" :loading="submitting">
          {{ editingStudent ? 'Update Student' : 'Create Student' }}
        </Button>
      </div>
    </form>
  </Modal>
</template>

<script setup>
import { ref, reactive, watch, onMounted } from 'vue'
import Modal from '@/components/ui/Modal.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Button from '@/components/ui/Button.vue'
import api from '@/services/api'

const props = defineProps({
  show: {
    type: Boolean,
    default: false
  },
  editingStudent: {
    type: Object,
    default: null
  },
  submitting: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['close', 'submit'])

// Form data
const formData = reactive({
  // Personal Information
  first_name: '',
  last_name: '',
  email: '',
  phone_number: '',
  date_of_birth: '',
  gender: '',
  nationality: '',
  address: '',
  
  // Academic Information
  university: '',
  program: '',
  intake: '',
  status: 'active',
  current_year: 1,
  current_semester: 1,
  
  // Emergency Contact
  emergency_contact_name: '',
  emergency_contact_phone: ''
})

// Form errors
const errors = ref({})

// Options
const universityOptions = ref([])
const programOptions = ref([])
const intakeOptions = ref([])

const genderOptions = [
  { value: 'male', label: 'Male' },
  { value: 'female', label: 'Female' },
  { value: 'other', label: 'Other' }
]

const statusOptions = [
  { value: 'active', label: 'Active' },
  { value: 'inactive', label: 'Inactive' },
  { value: 'suspended', label: 'Suspended' },
  { value: 'graduated', label: 'Graduated' },
  { value: 'withdrawn', label: 'Withdrawn' }
]

// Methods
const handleSubmit = () => {
  emit('submit', { ...formData })
}

const resetForm = () => {
  Object.keys(formData).forEach(key => {
    if (key === 'current_year' || key === 'current_semester') {
      formData[key] = 1
    } else if (key === 'status') {
      formData[key] = 'active'
    } else {
      formData[key] = ''
    }
  })
  errors.value = {}
}

const loadOptions = async () => {
  try {
    const [universitiesRes, programsRes, intakesRes] = await Promise.all([
      api.get('/universities/'),
      api.get('/admissions/programs/'),
      api.get('/admissions/intakes/')
    ])
    
    universityOptions.value = (universitiesRes.data.results || universitiesRes.data).map(u => ({
      value: u.id,
      label: u.name
    }))
    
    programOptions.value = (programsRes.data.results || programsRes.data).map(p => ({
      value: p.id,
      label: p.name
    }))
    
    intakeOptions.value = (intakesRes.data.results || intakesRes.data).map(i => ({
      value: i.id,
      label: i.name
    }))
  } catch (error) {
    console.error('Error loading options:', error)
  }
}

// Watch for editing student changes
watch(() => props.editingStudent, (newStudent) => {
  if (newStudent) {
    // Populate form with existing student data
    Object.keys(formData).forEach(key => {
      if (newStudent[key] !== undefined) {
        formData[key] = newStudent[key]
      }
    })
  } else {
    resetForm()
  }
}, { immediate: true })

// Watch for modal show/hide
watch(() => props.show, (show) => {
  if (show) {
    loadOptions()
    if (!props.editingStudent) {
      resetForm()
    }
  }
})

// Load options on mount
onMounted(() => {
  loadOptions()
})
</script>
