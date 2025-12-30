<template>
  <div class="flex items-center">
    <input
      :id="id"
      v-model="modelValue"
      type="checkbox"
      :disabled="disabled"
      :class="checkboxClasses"
      @change="$emit('update:modelValue', $event.target.checked)"
    />
    <label v-if="label" :for="id" class="ml-2 block text-sm text-gray-900">
      {{ label }}
      <span v-if="required" class="text-red-500 ml-1">*</span>
    </label>
  </div>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'Checkbox',
  props: {
    modelValue: {
      type: Boolean,
      default: false
    },
    id: {
      type: String,
      default: () => `checkbox-${Math.random().toString(36).substr(2, 9)}`
    },
    label: {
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
  emits: ['update:modelValue'],
  setup(props) {
    const checkboxClasses = computed(() => {
      return [
        'h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded',
        props.disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'
      ].join(' ')
    })

    return {
      checkboxClasses
    }
  }
}
</script>
