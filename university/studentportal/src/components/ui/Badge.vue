<template>
  <span
    :class="[
      'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
      variantClasses,
      sizeClasses
    ]"
  >
    <slot />
  </span>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'Badge',
  props: {
    variant: {
      type: String,
      default: 'primary',
      validator: (value) => [
        'primary',
        'secondary',
        'success',
        'warning',
        'error',
        'info',
        'gray'
      ].includes(value)
    },
    size: {
      type: String,
      default: 'md',
      validator: (value) => ['sm', 'md', 'lg'].includes(value)
    }
  },
  setup(props) {
    const variantClasses = computed(() => {
      const variants = {
        primary: 'bg-gradient-to-r from-indigo-100 to-purple-100 text-indigo-800 border border-indigo-200/50',
        secondary: 'bg-white/80 text-gray-800 border border-gray-200/50 backdrop-blur-sm',
        success: 'bg-gradient-to-r from-green-100 to-emerald-100 text-green-800 border border-green-200/50',
        warning: 'bg-gradient-to-r from-yellow-100 to-orange-100 text-yellow-800 border border-yellow-200/50',
        error: 'bg-gradient-to-r from-red-100 to-pink-100 text-red-800 border border-red-200/50',
        info: 'bg-gradient-to-r from-blue-100 to-cyan-100 text-blue-800 border border-blue-200/50',
        gray: 'bg-gray-100/80 text-gray-800 border border-gray-200/50 backdrop-blur-sm'
      }
      return variants[props.variant] || variants.primary
    })

    const sizeClasses = computed(() => {
      const sizes = {
        sm: 'px-2 py-0.5 text-xs',
        md: 'px-2.5 py-0.5 text-xs',
        lg: 'px-3 py-1 text-sm'
      }
      return sizes[props.size] || sizes.md
    })

    return {
      variantClasses,
      sizeClasses
    }
  }
}
</script>