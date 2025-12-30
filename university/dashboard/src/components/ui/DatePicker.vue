<template>
  <div class="mb-4">
    <label v-if="label" class="block text-sm font-medium text-gray-700 mb-1">
      {{ label }}
      <span v-if="required" class="text-red-500 ml-1">*</span>
    </label>
    <input
      :type="type"
      :value="formattedValue"
      :min="min"
      :max="max"
      :disabled="disabled"
      :class="inputClasses"
      @input="handleInput"
      @blur="$emit('blur', $event)"
      @focus="$emit('focus', $event)"
    />
    <p v-if="error" class="text-red-500 text-sm mt-1">{{ error }}</p>
  </div>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'DatePicker',
  props: {
    modelValue: {
      type: [String, Date],
      default: ''
    },
    type: {
      type: String,
      default: 'date'
    },
    label: {
      type: String,
      default: ''
    },
    min: {
      type: String,
      default: ''
    },
    max: {
      type: String,
      default: ''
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
    }
  },
  emits: ['update:modelValue', 'blur', 'focus'],
  setup(props, { emit }) {
    const formattedValue = computed(() => {
      if (!props.modelValue) return ''

      if (props.modelValue instanceof Date) {
        return props.modelValue.toISOString().split('T')[0]
      }

      if (typeof props.modelValue === 'string') {
        // If it's already in YYYY-MM-DD format, return as is
        if (/^\d{4}-\d{2}-\d{2}$/.test(props.modelValue)) {
          return props.modelValue
        }

        // Try to parse and format the date
        const date = new Date(props.modelValue)
        if (!isNaN(date.getTime())) {
          return date.toISOString().split('T')[0]
        }
      }

      return props.modelValue
    })

    const inputClasses = computed(() => {
      return [
        'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500',
        props.error ? 'border-red-500' : 'border-gray-300',
        props.disabled ? 'bg-gray-100 cursor-not-allowed' : 'bg-white'
      ].join(' ')
    })

    const handleInput = event => {
      const value = event.target.value
      emit('update:modelValue', value)
    }

    return {
      formattedValue,
      inputClasses,
      handleInput
    }
  }
}
</script>
