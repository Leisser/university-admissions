<template>
  <div class="space-y-2">
    <label v-if="label" :for="inputId" class="block text-sm font-semibold text-gray-700">
      {{ label }}
      <span v-if="required" class="text-red-500 ml-1">*</span>
    </label>

    <div class="relative">
      <div v-if="icon" class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
        <component :is="icon" class="h-5 w-5 text-gray-400" />
      </div>

      <input
        :id="inputId"
        :type="type"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :required="required"
        :class="inputClasses"
        @input="$emit('update:modelValue', $event.target.value)"
        @blur="$emit('blur', $event)"
        @focus="$emit('focus', $event)"
      />

      <div v-if="rightIcon" class="absolute inset-y-0 right-0 pr-3 flex items-center">
        <component :is="rightIcon" class="h-5 w-5 text-gray-400" />
      </div>
    </div>

    <p v-if="error" class="text-sm text-red-600 flex items-center space-x-1">
      <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
        />
      </svg>
      <span>{{ error }}</span>
    </p>

    <p v-else-if="hint" class="text-sm text-gray-500">{{ hint }}</p>
  </div>
</template>

<script>
import { computed, ref } from 'vue'

export default {
  name: 'Input',
  props: {
    modelValue: {
      type: [String, Number],
      default: ''
    },
    type: {
      type: String,
      default: 'text'
    },
    label: {
      type: String,
      default: ''
    },
    placeholder: {
      type: String,
      default: ''
    },
    hint: {
      type: String,
      default: ''
    },
    error: {
      type: String,
      default: ''
    },
    disabled: {
      type: Boolean,
      default: false
    },
    required: {
      type: Boolean,
      default: false
    },
    size: {
      type: String,
      default: 'md',
      validator: value => ['sm', 'md', 'lg'].includes(value)
    },
    icon: {
      type: [String, Object],
      default: null
    },
    rightIcon: {
      type: [String, Object],
      default: null
    }
  },
  emits: ['update:modelValue', 'blur', 'focus'],
  setup(props) {
    const inputId = ref(`input-${Math.random().toString(36).substr(2, 9)}`)

    const inputClasses = computed(() => {
      const baseClasses =
        'block w-full rounded-xl border border-gray-200/50 bg-white/80 backdrop-blur-sm text-gray-900 placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 transition-all duration-200'

      const sizeClasses = {
        sm: 'px-3 py-2 text-sm',
        md: 'px-4 py-3 text-base',
        lg: 'px-4 py-4 text-lg'
      }

      const stateClasses = props.error
        ? 'border-red-300 focus:border-red-500 focus:ring-red-500/20'
        : props.disabled
          ? 'bg-gray-50 text-gray-500 cursor-not-allowed'
          : ''

      const iconClasses = props.icon ? 'pl-10' : ''
      const rightIconClasses = props.rightIcon ? 'pr-10' : ''

      return [
        baseClasses,
        sizeClasses[props.size],
        stateClasses,
        iconClasses,
        rightIconClasses
      ].join(' ')
    })

    return {
      inputId,
      inputClasses
    }
  }
}
</script>
