<template>
  <div class="w-full">
    <div v-if="label" class="flex items-center justify-between mb-2">
      <label class="text-sm font-medium text-gray-700">
        {{ label }}
      </label>
      <span class="text-sm text-gray-500">
        {{ percentage }}%
      </span>
    </div>
    
    <div class="w-full bg-gray-200/50 backdrop-blur-sm rounded-full h-2 border border-white/30">
      <div
        :class="[
          'h-2 rounded-full transition-all duration-300 ease-in-out shadow-sm',
          variantClasses
        ]"
        :style="{ width: `${percentage}%` }"
      />
    </div>
    
    <div v-if="showText" class="mt-1 text-sm text-gray-600">
      {{ text }}
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'ProgressBar',
  props: {
    value: {
      type: Number,
      default: 0
    },
    max: {
      type: Number,
      default: 100
    },
    label: {
      type: String,
      default: ''
    },
    text: {
      type: String,
      default: ''
    },
    showText: {
      type: Boolean,
      default: false
    },
    variant: {
      type: String,
      default: 'primary',
      validator: (value) => ['primary', 'success', 'warning', 'error', 'info'].includes(value)
    },
    size: {
      type: String,
      default: 'md',
      validator: (value) => ['sm', 'md', 'lg'].includes(value)
    }
  },
  setup(props) {
    const percentage = computed(() => {
      const value = Math.max(0, Math.min(props.value, props.max))
      return Math.round((value / props.max) * 100)
    })

    const variantClasses = computed(() => {
      const variants = {
        primary: 'bg-gradient-to-r from-indigo-500 to-purple-600',
        success: 'bg-gradient-to-r from-green-500 to-emerald-600',
        warning: 'bg-gradient-to-r from-yellow-500 to-orange-500',
        error: 'bg-gradient-to-r from-red-500 to-pink-600',
        info: 'bg-gradient-to-r from-blue-500 to-cyan-600'
      }
      return variants[props.variant] || variants.primary
    })

    const sizeClasses = computed(() => {
      const sizes = {
        sm: 'h-1',
        md: 'h-2',
        lg: 'h-3'
      }
      return sizes[props.size] || sizes.md
    })

    return {
      percentage,
      variantClasses,
      sizeClasses
    }
  }
}
</script>