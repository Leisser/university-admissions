<template>
  <button
    :type="type"
    :disabled="disabled || loading"
    :class="buttonClasses"
    @click="handleClick"
  >
    <div v-if="loading" class="flex items-center">
      <svg class="animate-spin -ml-1 mr-2 h-4 w-4 text-current" fill="none" viewBox="0 0 24 24">
        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
      </svg>
      {{ loadingText }}
    </div>
    <div v-else class="flex items-center">
      <slot name="icon-left" />
      <span v-if="$slots.default">
        <slot />
      </span>
      <slot name="icon-right" />
    </div>
  </button>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'Button',
  props: {
    variant: {
      type: String,
      default: 'primary',
      validator: (value) => ['primary', 'secondary', 'success', 'warning', 'error', 'outline', 'ghost'].includes(value)
    },
    size: {
      type: String,
      default: 'md',
      validator: (value) => ['xs', 'sm', 'md', 'lg', 'xl'].includes(value)
    },
    type: {
      type: String,
      default: 'button'
    },
    disabled: {
      type: Boolean,
      default: false
    },
    loading: {
      type: Boolean,
      default: false
    },
    loadingText: {
      type: String,
      default: 'Loading...'
    },
    fullWidth: {
      type: Boolean,
      default: false
    }
  },
  emits: ['click'],
  setup(props, { emit }) {
    const sizeClasses = {
      xs: 'px-2 py-1 text-xs',
      sm: 'px-3 py-1.5 text-sm',
      md: 'px-4 py-2 text-sm',
      lg: 'px-6 py-3 text-base',
      xl: 'px-8 py-4 text-lg'
    }

    const variantClasses = {
      primary: 'bg-gradient-to-r from-indigo-500 to-purple-600 text-white hover:from-indigo-600 hover:to-purple-700 focus:ring-indigo-500 border-transparent shadow-lg hover:shadow-xl transition-all duration-200',
      secondary: 'bg-white/80 backdrop-blur-sm text-gray-700 border-gray-300/50 hover:bg-white/90 focus:ring-indigo-500 shadow-md hover:shadow-lg transition-all duration-200',
      success: 'bg-gradient-to-r from-green-500 to-emerald-600 text-white hover:from-green-600 hover:to-emerald-700 focus:ring-green-500 border-transparent shadow-lg hover:shadow-xl transition-all duration-200',
      warning: 'bg-gradient-to-r from-yellow-500 to-orange-500 text-white hover:from-yellow-600 hover:to-orange-600 focus:ring-yellow-500 border-transparent shadow-lg hover:shadow-xl transition-all duration-200',
      error: 'bg-gradient-to-r from-red-500 to-pink-600 text-white hover:from-red-600 hover:to-pink-700 focus:ring-red-500 border-transparent shadow-lg hover:shadow-xl transition-all duration-200',
      outline: 'bg-transparent text-indigo-600 border-indigo-600/50 hover:bg-indigo-50/50 focus:ring-indigo-500 backdrop-blur-sm transition-all duration-200',
      ghost: 'bg-transparent text-gray-700 hover:bg-white/50 focus:ring-gray-500 border-transparent backdrop-blur-sm transition-all duration-200'
    }

    const buttonClasses = computed(() => {
      return [
        'inline-flex items-center justify-center font-medium rounded-lg border transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2',
        sizeClasses[props.size],
        variantClasses[props.variant],
        props.fullWidth ? 'w-full' : '',
        (props.disabled || props.loading) ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'
      ].join(' ')
    })

    const handleClick = (event) => {
      if (!props.disabled && !props.loading) {
        emit('click', event)
      }
    }

    return {
      buttonClasses,
      handleClick
    }
  }
}
</script>
