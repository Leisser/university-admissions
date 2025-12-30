<template>
  <div :class="spinnerClasses">
    <div class="animate-spin rounded-full border-b-2" :class="borderClasses"></div>
  </div>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'Spinner',
  props: {
    size: {
      type: String,
      default: 'md',
      validator: value => ['sm', 'md', 'lg', 'xl'].includes(value)
    },
    color: {
      type: String,
      default: 'primary',
      validator: value => ['primary', 'white', 'gray'].includes(value)
    }
  },
  setup(props) {
    const sizeClasses = {
      sm: 'h-4 w-4',
      md: 'h-6 w-6',
      lg: 'h-8 w-8',
      xl: 'h-12 w-12'
    }

    const colorClasses = {
      primary: 'border-primary-600',
      white: 'border-white',
      gray: 'border-gray-600'
    }

    const spinnerClasses = computed(() => {
      return ['flex items-center justify-center', sizeClasses[props.size]].join(' ')
    })

    const borderClasses = computed(() => {
      return ['w-full h-full', colorClasses[props.color]].join(' ')
    })

    return {
      spinnerClasses,
      borderClasses
    }
  }
}
</script>
