<template>
  <div
    :class="[
      'animate-spin rounded-full border-2 border-gray-300 border-t-primary-500',
      sizeClasses
    ]"
  />
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'Spinner',
  props: {
    size: {
      type: String,
      default: 'md',
      validator: (value) => ['sm', 'md', 'lg', 'xl'].includes(value)
    }
  },
  setup(props) {
    const sizeClasses = computed(() => {
      const sizes = {
        sm: 'h-4 w-4',
        md: 'h-6 w-6',
        lg: 'h-8 w-8',
        xl: 'h-12 w-12'
      }
      return sizes[props.size] || sizes.md
    })

    return {
      sizeClasses
    }
  }
}
</script>