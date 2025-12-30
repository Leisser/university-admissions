<template>
  <div :class="cardClasses" :style="glassmorphismStyle">
    <div v-if="$slots.header || title" class="bg-gradient-to-r from-indigo-50/80 to-purple-50/80 px-6 py-4 border-b border-gray-200/50">
      <slot name="header">
        <h3 v-if="title" class="text-lg font-semibold text-gray-900">
          {{ title }}
        </h3>
        <p v-if="subtitle" class="text-sm text-gray-600 mt-1">
          {{ subtitle }}
        </p>
      </slot>
    </div>
    
    <div class="p-6">
      <slot />
    </div>
    
    <div v-if="$slots.footer" class="px-6 py-4 border-t border-gray-200/50 bg-gray-50/50">
      <slot name="footer" />
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'Card',
  props: {
    title: {
      type: String,
      default: ''
    },
    subtitle: {
      type: String,
      default: ''
    },
    variant: {
      type: String,
      default: 'default',
      validator: (value) => ['default', 'elevated', 'outlined', 'filled'].includes(value)
    },
    padding: {
      type: String,
      default: 'default',
      validator: (value) => ['none', 'sm', 'default', 'lg'].includes(value)
    }
  },
  setup(props) {
    const variantClasses = {
      default: 'rounded-xl overflow-hidden',
      elevated: 'rounded-xl overflow-hidden shadow-lg',
      outlined: 'rounded-xl overflow-hidden border-2',
      filled: 'rounded-xl overflow-hidden'
    }

    const paddingClasses = {
      none: '',
      sm: 'p-4',
      default: 'p-6',
      lg: 'p-8'
    }

    const cardClasses = computed(() => {
      return [
        'card',
        variantClasses[props.variant],
        paddingClasses[props.padding]
      ].join(' ')
    })

    const glassmorphismStyle = {
      borderRadius: '10px',
      border: '2px solid rgba(255, 255, 255, 0.60)',
      background: 'linear-gradient(97deg, rgba(255, 255, 255, 0.60) 0%, rgba(255, 255, 255, 0.10) 95.92%)',
      boxShadow: '0 8px 32px 0 rgba(0, 0, 0, 0.12), 0 4px 16px 0 rgba(0, 0, 0, 0.08)',
      backdropFilter: 'blur(2px)'
    }

    return {
      cardClasses,
      glassmorphismStyle
    }
  }
}
</script>
