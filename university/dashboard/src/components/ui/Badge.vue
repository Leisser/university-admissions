<template>
  <span :class="badgeClasses">
    <slot></slot>
  </span>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'Badge',
  props: {
    variant: {
      type: String,
      default: 'default',
      validator: value =>
        ['default', 'primary', 'success', 'warning', 'error', 'info'].includes(value)
    },
    size: {
      type: String,
      default: 'md',
      validator: value => ['sm', 'md', 'lg'].includes(value)
    }
  },
  setup(props) {
    const sizeClasses = {
      sm: 'px-2 py-1 text-xs',
      md: 'px-2.5 py-0.5 text-sm',
      lg: 'px-3 py-1 text-base'
    }

    const variantClasses = {
      default: 'bg-gray-100 text-gray-800',
      primary: 'bg-primary-100 text-primary-800',
      success: 'bg-success-100 text-success-800',
      warning: 'bg-warning-100 text-warning-800',
      error: 'bg-error-100 text-error-800',
      info: 'bg-blue-100 text-blue-800'
    }

    const badgeClasses = computed(() => {
      return [
        'inline-flex items-center font-medium rounded-full',
        sizeClasses[props.size],
        variantClasses[props.variant]
      ].join(' ')
    })

    return {
      badgeClasses
    }
  }
}
</script>
