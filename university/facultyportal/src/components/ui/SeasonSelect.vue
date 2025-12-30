<template>
  <div class="mb-4">
    <label v-if="label" class="block text-sm font-medium text-gray-700 mb-1">
      {{ label }}
      <span v-if="required" class="text-red-500 ml-1">*</span>
    </label>
    <div class="relative">
      <select
        :value="modelValue"
        :disabled="disabled"
        :class="selectClasses"
        @change="handleSelectChange"
      >
        <option value="">{{ placeholder }}</option>
        <option v-for="option in seasonOptions" :key="option.value" :value="option.value">
          {{ option.label }}
        </option>
        <option value="__add_season__" class="text-blue-600 font-medium">+ Add New Season</option>
      </select>
      <div v-if="loading" class="absolute inset-y-0 right-0 flex items-center pr-3">
        <svg class="animate-spin h-4 w-4 text-gray-400" fill="none" viewBox="0 0 24 24">
          <circle
            class="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            stroke-width="4"
          ></circle>
          <path
            class="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
          ></path>
        </svg>
      </div>
    </div>
    <p v-if="error" class="text-red-500 text-sm mt-1">{{ error }}</p>

    <!-- Add Season Modal -->
    <Modal :is-open="showAddModal" title="Add New Season" size="md" @close="closeAddModal">
      <div class="max-h-[70vh] overflow-y-auto">
        <form @submit.prevent="handleAddSeason" class="space-y-6">
          <div>
            <Input
              v-model="newSeason.name"
              label="Season Name"
              placeholder="e.g., Fall 2024, Spring 2025, 2025/2026"
              :error="addErrors.name"
              required
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">
              Season Type
              <span class="text-red-500 ml-1">*</span>
            </label>
            <select
              v-model="newSeason.season_type"
              class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              :class="{ 'border-red-500': addErrors.season_type }"
            >
              <option value="">Select Season Type</option>
              <option value="year">Year</option>
              <option value="semester">Semester</option>
              <option value="trimester">Trimester</option>
              <option value="quarter">Quarter</option>
              <option value="term">Term</option>
              <option value="session">Session</option>
              <option value="cohort">Cohort</option>
              <option value="batch">Batch</option>
              <option value="class">Class</option>
              <option value="phase">Phase</option>
              <option value="level">Level</option>
              <option value="stage">Stage</option>
              <option value="cycle">Cycle</option>
            </select>
            <p v-if="addErrors.season_type" class="text-red-500 text-sm mt-1">
              {{ addErrors.season_type }}
            </p>
          </div>

          <div>
            <Textarea
              v-model="newSeason.description"
              label="Description"
              placeholder="Optional description for this season"
              :error="addErrors.description"
            />
          </div>

          <div class="flex items-center">
            <input
              id="is_active"
              v-model="newSeason.is_active"
              type="checkbox"
              class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
            />
            <label for="is_active" class="ml-2 block text-sm text-gray-900"> Active Season </label>
          </div>

          <div v-if="addErrors.general" class="text-red-500 text-sm">
            {{ addErrors.general }}
          </div>
        </form>
      </div>

      <div class="flex justify-end space-x-3 pt-6 border-t border-gray-200 mt-6">
        <button
          type="button"
          @click="closeAddModal"
          class="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
        >
          Cancel
        </button>
        <button
          type="submit"
          :disabled="submitting"
          @click="handleAddSeason"
          class="px-4 py-2 text-sm font-medium text-white bg-primary-600 border border-transparent rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {{ submitting ? 'Adding...' : 'Add Season' }}
        </button>
      </div>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import Modal from './Modal.vue'
import Input from './Input.vue'
import Textarea from './Textarea.vue'

export default {
  name: 'SeasonSelect',
  components: {
    Modal,
    Input,
    Textarea
  },
  props: {
    modelValue: {
      type: [String, Number],
      default: ''
    },
    label: {
      type: String,
      default: ''
    },
    placeholder: {
      type: String,
      default: 'Select Season'
    },
    error: {
      type: String,
      default: ''
    },
    required: {
      type: Boolean,
      default: false
    },
    disabled: {
      type: Boolean,
      default: false
    },
    universityId: {
      type: String,
      default: ''
    }
  },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    const seasonOptions = ref([])
    const loading = ref(false)
    const showAddModal = ref(false)
    const submitting = ref(false)

    const newSeason = reactive({
      name: '',
      season_type: '',
      description: '',
      is_active: true
    })

    const addErrors = reactive({})

    const selectClasses = computed(() => {
      return [
        'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500',
        props.error ? 'border-red-500' : 'border-gray-300',
        props.disabled ? 'bg-gray-100 cursor-not-allowed' : 'bg-white',
        'pr-10'
      ].join(' ')
    })

    const fetchSeasons = async () => {
      const authStore = useAuthStore()

      // Initialize auth from localStorage if not already done
      if (!authStore.user && localStorage.getItem('token')) {
        authStore.initializeAuth()
      }

      // Only fetch seasons if user is authenticated
      if (!authStore.isAuthenticated) {
        console.log('User not authenticated, skipping season fetch')
        return
      }

      loading.value = true
      try {
        const response = await api.get('/admissions/season-names/')
        const seasons = response.data.results || response.data
        seasonOptions.value = seasons.map(season => ({
          value: season.id,
          label: season.name
        }))
      } catch (error) {
        console.error('Error fetching seasons:', error)
        // Don't show error to user, just log it
      } finally {
        loading.value = false
      }
    }

    const handleSelectChange = event => {
      const value = event.target.value
      if (value === '__add_season__') {
        showAddModal.value = true
        // Reset the select to previous value
        event.target.value = props.modelValue
      } else {
        emit('update:modelValue', value)
      }
    }

    const handleAddSeason = async () => {
      submitting.value = true
      Object.keys(addErrors).forEach(key => delete addErrors[key])

      try {
        const authStore = useAuthStore()
        console.log('Creating season - User authenticated:', authStore.isAuthenticated)
        console.log('Creating season - User:', authStore.user)
        console.log('Creating season - Season data:', newSeason)

        // Ensure user is authenticated before making the request
        if (!authStore.isAuthenticated) {
          console.error('User not authenticated, cannot create season')
          addErrors.general = 'You must be logged in to create a season.'
          return
        }

        // Verify session is still valid
        const sessionCheck = await authStore.getCurrentUser()
        if (!sessionCheck.success) {
          console.error('Session invalid, redirecting to login')
          addErrors.general = 'Your session has expired. Please log in again.'
          return
        }

        console.log('Making API request to create season...')
        const response = await api.post('/admissions/season-names/', newSeason)
        console.log('API response received:', response.status, response.data)

        if (response.status === 201) {
          console.log('Season created successfully:', response.data)
          // Add the new season to the options
          const newOption = {
            value: response.data.id,
            label: response.data.name
          }
          seasonOptions.value.unshift(newOption)

          // Select the new season
          emit('update:modelValue', response.data.id)

          // Close modal and reset form
          closeAddModal()
        }
      } catch (error) {
        console.error('Error creating season:', error)
        console.error('Error response:', error.response)
        if (error.response?.data) {
          Object.assign(addErrors, error.response.data)
        } else {
          addErrors.general = 'Failed to add season. Please try again.'
        }
      } finally {
        submitting.value = false
      }
    }

    const closeAddModal = () => {
      showAddModal.value = false
      Object.keys(newSeason).forEach(key => {
        if (key === 'is_active') {
          newSeason[key] = true
        } else {
          newSeason[key] = ''
        }
      })
      Object.keys(addErrors).forEach(key => delete addErrors[key])
    }

    // Watch for university changes to refetch seasons
    watch(
      () => props.universityId,
      newUniversityId => {
        if (newUniversityId) {
          fetchSeasons()
        }
      }
    )

    // Watch for authentication state changes
    watch(
      () => {
        const authStore = useAuthStore()
        return authStore.isAuthenticated
      },
      isAuthenticated => {
        if (isAuthenticated) {
          fetchSeasons()
        }
      }
    )

    onMounted(() => {
      // Only fetch seasons if user is authenticated
      const authStore = useAuthStore()
      if (authStore.isAuthenticated) {
        fetchSeasons()
      }
    })

    return {
      seasonOptions,
      loading,
      showAddModal,
      submitting,
      newSeason,
      addErrors,
      selectClasses,
      handleSelectChange,
      handleAddSeason,
      closeAddModal
    }
  }
}
</script>
