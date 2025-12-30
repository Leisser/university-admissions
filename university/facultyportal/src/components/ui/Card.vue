<template>
  <div :class="cardClasses" :style="glassmorphismStyle">
    <div
      v-if="title || $slots.header"
      class="px-6 py-4 border-b border-gray-200/50 bg-gradient-to-r from-indigo-50/50 to-purple-50/50"
    >
      <div class="flex items-center justify-between">
        <div class="flex items-center space-x-3">
          <div
            v-if="icon"
            class="w-8 h-8 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-lg flex items-center justify-center"
          >
            <component :is="icon" class="h-4 w-4 text-white" />
          </div>
          <div>
            <h3 v-if="title" class="text-lg font-semibold text-gray-900">{{ title }}</h3>
            <p v-if="subtitle" class="text-sm text-gray-600">{{ subtitle }}</p>
          </div>
        </div>
        <div v-if="$slots.actions" class="flex items-center space-x-2">
          <slot name="actions"></slot>
        </div>
      </div>
    </div>

    <div class="p-6">
      <slot></slot>
    </div>

    <div
      v-if="$slots.footer"
      class="px-6 py-4 border-t border-gray-200/50 bg-gradient-to-r from-gray-50/50 to-gray-100/30"
    >
      <slot name="footer"></slot>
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
    icon: {
      type: [String, Object, Function],
      default: null
    },
    variant: {
      type: String,
      default: 'default',
      validator: value => ['default', 'elevated', 'outlined', 'filled'].includes(value)
    },
    padding: {
      type: String,
      default: 'normal',
      validator: value => ['none', 'sm', 'normal', 'lg'].includes(value)
    }
  },
  setup(props) {
    const glassmorphismStyle = {
      borderRadius: '10px',
      border: '2px solid rgba(255, 255, 255, 0.60)',
      background:
        'linear-gradient(97deg, rgba(239, 239, 239, 0.52) 0%, rgba(239, 239, 239, 0.09) 95.92%)',
      boxShadow: '0 4px 4px 0 rgba(0, 0, 0, 0.25)',
      backdropFilter: 'blur(2px)'
    }

    const cardClasses = computed(() => {
      const baseClasses = 'overflow-hidden'

      const variantClasses = {
        default: '',
        elevated: 'hover:shadow-xl transition-shadow duration-300',
        outlined: 'border-2 border-white/80',
        filled: 'border-white/40'
      }

      const paddingClasses = {
        none: '',
        sm: 'p-4',
        normal: 'p-6',
        lg: 'p-8'
      }

      return [baseClasses, variantClasses[props.variant], paddingClasses[props.padding]].join(' ')
    })

    return {
      cardClasses,
      glassmorphismStyle
    }
  }
}
</script>
