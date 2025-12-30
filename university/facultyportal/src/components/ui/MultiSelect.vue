<template>
  <div class="relative">
    <label v-if="label" class="block text-sm font-medium text-gray-700 mb-2">
      {{ label }}
      <span v-if="required" class="text-red-500">*</span>
    </label>

    <!-- Selected items display -->
    <div v-if="selectedItems.length > 0" class="flex flex-wrap gap-2 mb-2">
      <span
        v-for="item in selectedItems"
        :key="item.value"
        class="inline-flex items-center px-3 py-1 rounded-full text-sm bg-primary-100 text-primary-800"
      >
        {{ item.label }}
        <button
          type="button"
          @click="removeItem(item.value)"
          class="ml-2 text-primary-600 hover:text-primary-800"
        >
          <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M6 18L18 6M6 6l12 12"
            />
          </svg>
        </button>
      </span>
    </div>

    <!-- Dropdown trigger -->
    <div class="relative">
      <input
        ref="searchInput"
        v-model="searchQuery"
        type="text"
        :placeholder="placeholder"
        :class="inputClasses"
        @focus="showDropdown = true"
        @blur="handleBlur"
        @keydown="handleKeydown"
        readonly
      />
      <div class="absolute inset-y-0 right-0 flex items-center pr-3">
        <svg
          class="w-5 h-5 text-gray-400 transition-transform duration-200"
          :class="{ 'rotate-180': showDropdown }"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M19 9l-7 7-7-7"
          />
        </svg>
      </div>
    </div>

    <!-- Dropdown -->
    <div
      v-if="showDropdown"
      class="absolute z-50 w-full mt-1 bg-white border border-gray-300 rounded-lg shadow-lg max-h-80 overflow-y-auto"
    >
      <!-- Search input inside dropdown -->
      <div class="p-3 border-b border-gray-200">
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search..."
          class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          @click.stop
        />
      </div>

      <!-- Options -->
      <div class="py-2">
        <div
          v-for="option in filteredOptions"
          :key="option.value"
          :class="optionClasses(option)"
          @click="toggleOption(option)"
          @mousedown.prevent
        >
          <div class="flex items-center">
            <input
              :checked="isSelected(option.value)"
              type="checkbox"
              class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded mr-3"
              readonly
            />
            <div class="flex-1">
              <div class="text-sm font-medium text-gray-900">{{ option.label }}</div>
              <div v-if="option.description" class="text-sm text-gray-500">
                {{ option.description }}
              </div>
            </div>
          </div>
        </div>

        <div v-if="filteredOptions.length === 0" class="px-4 py-3 text-sm text-gray-500">
          No options found
        </div>
      </div>
    </div>

    <!-- Error message -->
    <p v-if="error" class="text-red-500 text-sm mt-1">{{ error }}</p>
  </div>
</template>

<script>
import { ref, computed, watch, nextTick } from 'vue'

export default {
  name: 'MultiSelect',
  props: {
    modelValue: {
      type: Array,
      default: () => []
    },
    options: {
      type: Array,
      required: true
    },
    label: {
      type: String,
      default: ''
    },
    placeholder: {
      type: String,
      default: 'Select options...'
    },
    error: {
      type: String,
      default: ''
    },
    required: {
      type: Boolean,
      default: false
    },
    searchable: {
      type: Boolean,
      default: true
    }
  },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    const showDropdown = ref(false)
    const searchQuery = ref('')
    const searchInput = ref(null)

    const selectedItems = computed(() => {
      return props.options.filter(option => props.modelValue.includes(option.value))
    })

    const filteredOptions = computed(() => {
      if (!props.searchable || !searchQuery.value) {
        return props.options
      }

      const query = searchQuery.value.toLowerCase()
      return props.options.filter(
        option =>
          option.label.toLowerCase().includes(query) ||
          (option.description && option.description.toLowerCase().includes(query))
      )
    })

    const inputClasses = computed(() => {
      return [
        'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all duration-200 cursor-pointer',
        props.error ? 'border-red-500 bg-red-50' : 'border-gray-300 bg-white hover:border-gray-400'
      ].join(' ')
    })

    const optionClasses = option => {
      return [
        'px-4 py-3 cursor-pointer hover:bg-gray-100 transition-colors duration-150',
        isSelected(option.value) ? 'bg-primary-50' : ''
      ].join(' ')
    }

    const isSelected = value => {
      return props.modelValue.includes(value)
    }

    const toggleOption = option => {
      const newValue = [...props.modelValue]
      const index = newValue.indexOf(option.value)

      if (index > -1) {
        newValue.splice(index, 1)
      } else {
        newValue.push(option.value)
      }

      emit('update:modelValue', newValue)
    }

    const removeItem = value => {
      const newValue = props.modelValue.filter(item => item !== value)
      emit('update:modelValue', newValue)
    }

    const handleBlur = () => {
      // Delay hiding to allow click events to register
      setTimeout(() => {
        showDropdown.value = false
      }, 150)
    }

    const handleKeydown = event => {
      if (event.key === 'Escape') {
        showDropdown.value = false
      }
    }

    // Reset search when dropdown closes
    watch(showDropdown, newVal => {
      if (!newVal) {
        searchQuery.value = ''
      } else if (props.searchable && searchInput.value) {
        nextTick(() => {
          searchInput.value.focus()
        })
      }
    })

    return {
      showDropdown,
      searchQuery,
      searchInput,
      selectedItems,
      filteredOptions,
      inputClasses,
      optionClasses,
      isSelected,
      toggleOption,
      removeItem,
      handleBlur,
      handleKeydown
    }
  }
}
</script>
