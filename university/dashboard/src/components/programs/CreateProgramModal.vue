<template>
  <Modal
    :is-open="show"
    :title="editingProgram ? 'Edit Program' : 'Create New Program'"
    size="2xl"
    @close="$emit('close')"
  >
    <form @submit.prevent="handleSubmit" class="space-y-6">
      <!-- Basic Information -->
      <h3 class="text-lg font-medium text-gray-900 border-b pb-2 mb-4">Basic Information</h3>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input
          v-model="formData.name"
          label="Program Name"
          :error="errors.name"
          required
        />
        <Input
          v-model="formData.code"
          label="Program Code"
          :error="errors.code"
          required
        />
        <Select
          v-model="formData.degree_type"
          label="Degree Type"
          :options="degreeTypeOptions"
          :error="errors.degree_type"
          required
        />
        <Select
          v-model="formData.study_mode"
          label="Study Mode"
          :options="studyModeOptions"
          :error="errors.study_mode"
          required
        />
        <Input
          v-model="formData.duration_years"
          label="Duration (Years)"
          type="number"
          step="0.5"
          min="0.5"
          max="10"
          :error="errors.duration_years"
          required
        />
        <Input
          v-model="formData.credits"
          label="Total Credits"
          type="number"
          min="1"
          :error="errors.credits"
        />
      </div>

      <!-- Program Details -->
      <h3 class="text-lg font-medium text-gray-900 border-b pb-2 mb-4 pt-6">Program Details</h3>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Select
          v-model="formData.university"
          label="University"
          :options="universityOptions"
          :error="errors.university"
          required
        />
        <Select
          v-model="formData.department"
          label="Department"
          :options="departmentOptions"
          :error="errors.department"
        />
        <Input
          v-model="formData.tuition_fee"
          label="Tuition Fee (UGX)"
          type="number"
          min="0"
          :error="errors.tuition_fee"
        />
        <Input
          v-model="formData.application_fee"
          label="Application Fee (UGX)"
          type="number"
          min="0"
          :error="errors.application_fee"
        />
      </div>

      <!-- Description -->
      <div>
        <Textarea
          v-model="formData.description"
          label="Program Description"
          :error="errors.description"
          rows="4"
          required
        />
      </div>

      <!-- Requirements -->
      <h3 class="text-lg font-medium text-gray-900 border-b pb-2 mb-4 pt-6">Admission Requirements</h3>
      <div class="mb-4">
        <Textarea
          v-model="formData.requirements"
          label="Admission Requirements"
          :error="errors.requirements"
          rows="3"
          required
          placeholder="Describe the admission requirements for this program..."
        />
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input
          v-model="formData.minimum_gpa"
          label="Minimum GPA"
          type="number"
          step="0.1"
          min="0"
          max="4"
          :error="errors.minimum_gpa"
        />
        <Input
          v-model="formData.minimum_english_score"
          label="Minimum English Score"
          type="number"
          min="0"
          :error="errors.minimum_english_score"
        />
        <Input
          v-model="formData.minimum_math_score"
          label="Minimum Math Score"
          type="number"
          min="0"
          :error="errors.minimum_math_score"
        />
        <Input
          v-model="formData.minimum_science_score"
          label="Minimum Science Score"
          type="number"
          min="0"
          :error="errors.minimum_science_score"
        />
      </div>

      <!-- Program Status -->
      <h3 class="text-lg font-medium text-gray-900 border-b pb-2 mb-4 pt-6">Program Status</h3>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div class="flex items-center mt-6">
          <input
            type="checkbox"
            v-model="formData.is_active"
            id="is_active"
            class="h-4 w-4 text-primary-600 border-gray-300 rounded"
          />
          <label for="is_active" class="ml-2 block text-sm text-gray-900">Active Program</label>
        </div>
        <div class="flex items-center mt-6">
          <input
            type="checkbox"
            v-model="formData.is_featured"
            id="is_featured"
            class="h-4 w-4 text-primary-600 border-gray-300 rounded"
          />
          <label for="is_featured" class="ml-2 block text-sm text-gray-900">Featured Program</label>
        </div>
      </div>

      <!-- Important Dates -->
      <h3 class="text-lg font-medium text-gray-900 border-b pb-2 mb-4 pt-6">Important Dates</h3>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <DatePicker
          v-model="formData.application_deadline"
          label="Application Deadline"
          :error="errors.application_deadline"
        />
        <DatePicker
          v-model="formData.start_date"
          label="Program Start Date"
          :error="errors.start_date"
        />
      </div>

      <div class="flex justify-end space-x-3 pt-4">
        <Button variant="secondary" @click="$emit('close')">Cancel</Button>
        <Button type="submit" :loading="submitting">
          {{ editingProgram ? 'Update Program' : 'Create Program' }}
        </Button>
      </div>
    </form>
  </Modal>
</template>

<script setup>
import { ref, reactive, watch, onMounted } from 'vue'
import api from '@/services/api'
import Modal from '@/components/ui/Modal.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Textarea from '@/components/ui/Textarea.vue'
import DatePicker from '@/components/ui/DatePicker.vue'

const props = defineProps({
  show: {
    type: Boolean,
    default: false
  },
  editingProgram: {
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
  name: '',
  code: '',
  degree_type: '',
  study_mode: '',
  duration_years: 3,
  credits: 120,
  university: '',
  department: '',
  tuition_fee: '',
  application_fee: '',
  description: '',
  requirements: '',
  minimum_gpa: '',
  minimum_english_score: '',
  minimum_math_score: '',
  minimum_science_score: '',
  is_active: true,
  is_featured: false,
  application_deadline: '',
  start_date: ''
})

// Errors
const errors = reactive({})

// Options
const degreeTypeOptions = [
  { value: 'certificate', label: 'Certificate' },
  { value: 'diploma', label: 'Diploma' },
  { value: 'bachelor', label: 'Bachelor' },
  { value: 'master', label: 'Master' },
  { value: 'phd', label: 'PhD' }
]

const studyModeOptions = [
  { value: 'full_time', label: 'Full Time' },
  { value: 'part_time', label: 'Part Time' },
  { value: 'online', label: 'Online' },
  { value: 'hybrid', label: 'Hybrid' }
]

const universityOptions = ref([])
const departmentOptions = ref([])

// Watch for editing program changes
watch(() => props.editingProgram, (newProgram) => {
  if (newProgram) {
    Object.assign(formData, {
      name: newProgram.name || '',
      code: newProgram.code || '',
      degree_type: newProgram.degree_type || '',
      study_mode: newProgram.study_mode || '',
      duration_years: newProgram.duration_years || 3,
      credits: newProgram.credits || 120,
      university: newProgram.university || '',
      department: newProgram.department || '',
      tuition_fee: newProgram.tuition_fee || '',
      application_fee: newProgram.application_fee || '',
      description: newProgram.description || '',
      requirements: newProgram.requirements || '',
      minimum_gpa: newProgram.minimum_gpa || '',
      minimum_english_score: newProgram.minimum_english_score || '',
      minimum_math_score: newProgram.minimum_math_score || '',
      minimum_science_score: newProgram.minimum_science_score || '',
      is_active: newProgram.is_active !== false,
      is_featured: newProgram.is_featured || false,
      application_deadline: newProgram.application_deadline || '',
      start_date: newProgram.start_date || ''
    })
  } else {
    // Reset form when not editing
    Object.assign(formData, {
      name: '',
      code: '',
      degree_type: '',
      study_mode: '',
      duration_years: 3,
      credits: 120,
      university: '',
      department: '',
      tuition_fee: '',
      application_fee: '',
      description: '',
      requirements: '',
      minimum_gpa: '',
      minimum_english_score: '',
      minimum_math_score: '',
      minimum_science_score: '',
      is_active: true,
      is_featured: false,
      application_deadline: '',
      start_date: ''
    })
  }
}, { immediate: true })

// Fetch options
const fetchOptions = async () => {
  try {
    const [universitiesRes] = await Promise.all([
      api.get('/universities/')
    ])
    
    universityOptions.value = (universitiesRes.data.results || universitiesRes.data).map(uni => ({
      value: uni.id,
      label: uni.name
    }))
    
    // For now, use static department options
    // In a real app, this would come from an API
    departmentOptions.value = [
      { value: 'computer_science', label: 'Computer Science' },
      { value: 'business', label: 'Business Administration' },
      { value: 'engineering', label: 'Engineering' },
      { value: 'medicine', label: 'Medicine' },
      { value: 'law', label: 'Law' },
      { value: 'education', label: 'Education' },
      { value: 'arts', label: 'Arts & Humanities' },
      { value: 'sciences', label: 'Natural Sciences' }
    ]
  } catch (error) {
    console.error('Error fetching options:', error)
  }
}

// Handle form submission
const handleSubmit = () => {
  // Clear previous errors
  Object.keys(errors).forEach(key => delete errors[key])
  
  // Basic validation
  if (!formData.name.trim()) {
    errors.name = 'Program name is required'
  }
  if (!formData.code.trim()) {
    errors.code = 'Program code is required'
  }
  if (!formData.degree_type) {
    errors.degree_type = 'Degree type is required'
  }
  if (!formData.study_mode) {
    errors.study_mode = 'Study mode is required'
  }
  if (!formData.university) {
    errors.university = 'University is required'
  }
  if (!formData.description.trim()) {
    errors.description = 'Program description is required'
  }
  if (!formData.requirements.trim()) {
    errors.requirements = 'Admission requirements are required'
  }
  
  // If there are errors, don't submit
  if (Object.keys(errors).length > 0) {
    return
  }
  
  // Emit the submit event with form data
  emit('submit', { ...formData })
}

onMounted(() => {
  fetchOptions()
})
</script>
