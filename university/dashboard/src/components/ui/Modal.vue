<template>
  <div v-if="isOpen" class="fixed inset-0 z-50 overflow-y-auto">
    <div class="flex items-center justify-center min-h-screen px-4 py-8 text-center">
      <div class="fixed inset-0 transition-all duration-300" @click="$emit('close')">
        <div class="absolute inset-0 bg-black/50 backdrop-blur-sm"></div>
      </div>

      <div
        :class="modalClasses"
        class="relative transform transition-all duration-300 ease-out"
        :style="glassmorphismStyle"
      >
        <div
          class="bg-gradient-to-r from-indigo-50/80 to-purple-50/80 px-6 py-4 border-b border-gray-200/50"
        >
          <div class="flex items-center justify-between">
            <div class="flex items-center space-x-3">
              <div
                class="w-8 h-8 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-lg flex items-center justify-center"
              >
                <svg
                  class="h-4 w-4 text-white"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
              </div>
              <h3 class="text-lg font-bold text-gray-900">{{ title }}</h3>
            </div>
            <button
              @click="$emit('close')"
              class="p-2 text-gray-400 hover:text-gray-600 hover:bg-white/50 rounded-lg transition-all duration-200"
            >
              <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M6 18L18 6M6 6l12 12"
                />
              </svg>
            </button>
          </div>
        </div>
        <div class="p-6">
          <slot></slot>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'Modal',
  props: {
    isOpen: {
      type: Boolean,
      required: true
    },
    title: {
      type: String,
      default: ''
    },
    size: {
      type: String,
      default: 'md',
      validator: value => ['sm', 'md', 'lg', 'xl', 'full'].includes(value)
    }
  },
  emits: ['close'],
  setup(props) {
    const sizeClasses = {
      sm: 'max-w-md',
      md: 'max-w-lg',
      lg: 'max-w-2xl',
      xl: 'max-w-4xl',
      full: 'max-w-7xl'
    }

    const glassmorphismStyle = {
      borderRadius: '10px',
      border: '2px solid rgba(255, 255, 255, 0.60)',
      background:
        'linear-gradient(97deg, rgba(239, 239, 239, 0.52) 0%, rgba(239, 239, 239, 0.09) 95.92%)',
      boxShadow: '0 4px 4px 0 rgba(0, 0, 0, 0.25)',
      backdropFilter: 'blur(2px)'
    }

    const modalClasses = computed(() => {
      return [
        'relative text-left overflow-hidden transform transition-all w-full',
        sizeClasses[props.size]
      ].join(' ')
    })

    return {
      modalClasses,
      glassmorphismStyle
    }
  }
}
</script>
