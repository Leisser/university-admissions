<template>
  <Teleport to="body">
    <Transition
      enter-active-class="transition-opacity duration-300"
      enter-from-class="opacity-0"
      enter-to-class="opacity-100"
      leave-active-class="transition-opacity duration-300"
      leave-from-class="opacity-100"
      leave-to-class="opacity-0"
    >
      <div
        v-if="isOpen"
        class="fixed inset-0 z-50 overflow-y-auto"
        @click="handleBackdropClick"
      >
        <div class="flex min-h-full items-center justify-center p-4 text-center sm:p-0">
          <!-- Backdrop -->
          <div class="fixed inset-0 bg-black/50 backdrop-blur-sm transition-opacity" />
          
          <!-- Modal -->
          <Transition
            enter-active-class="transition-all duration-300"
            enter-from-class="opacity-0 translate-y-4 sm:translate-y-0 sm:scale-95"
            enter-to-class="opacity-100 translate-y-0 sm:scale-100"
            leave-active-class="transition-all duration-300"
            leave-from-class="opacity-100 translate-y-0 sm:scale-100"
            leave-to-class="opacity-0 translate-y-4 sm:translate-y-0 sm:scale-95"
          >
            <div
              v-if="isOpen"
              :class="modalClasses"
              @click.stop
            >
              <!-- Header -->
              <div v-if="title || $slots.header" class="flex items-center justify-between p-6 border-b border-gray-200/50 bg-gradient-to-r from-indigo-50/50 to-purple-50/50">
                <div>
                  <h3 v-if="title" class="text-lg font-semibold text-gray-900">
                    {{ title }}
                  </h3>
                  <p v-if="subtitle" class="text-sm text-gray-600 mt-1">
                    {{ subtitle }}
                  </p>
                </div>
                <button
                  v-if="showCloseButton"
                  type="button"
                  class="text-gray-400 hover:text-gray-600 focus:outline-none focus:ring-2 focus:ring-indigo-500 rounded-lg p-1 hover:bg-white/50 transition-all duration-200"
                  @click="$emit('close')"
                >
                  <XMarkIcon class="h-6 w-6" />
                </button>
                <slot name="header" />
              </div>
              
              <!-- Body -->
              <div class="p-6">
                <slot />
              </div>
              
              <!-- Footer -->
              <div v-if="$slots.footer" class="flex items-center justify-end space-x-3 p-6 border-t border-gray-200/50 bg-gradient-to-r from-gray-50/50 to-gray-100/30">
                <slot name="footer" />
              </div>
            </div>
          </Transition>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script>
import { computed, onMounted, onUnmounted } from 'vue'
import { XMarkIcon } from '@heroicons/vue/24/outline'

export default {
  name: 'Modal',
  components: {
    XMarkIcon
  },
  props: {
    isOpen: {
      type: Boolean,
      default: false
    },
    title: {
      type: String,
      default: ''
    },
    subtitle: {
      type: String,
      default: ''
    },
    size: {
      type: String,
      default: 'md',
      validator: (value) => ['sm', 'md', 'lg', 'xl', '2xl', 'full'].includes(value)
    },
    showCloseButton: {
      type: Boolean,
      default: true
    },
    closeOnBackdrop: {
      type: Boolean,
      default: true
    },
    closeOnEscape: {
      type: Boolean,
      default: true
    }
  },
  emits: ['close'],
  setup(props, { emit }) {
    const sizeClasses = {
      sm: 'sm:max-w-sm',
      md: 'sm:max-w-md',
      lg: 'sm:max-w-lg',
      xl: 'sm:max-w-xl',
      '2xl': 'sm:max-w-2xl',
      full: 'sm:max-w-full'
    }

    const modalClasses = computed(() => {
      return [
        'relative transform overflow-hidden rounded-2xl bg-white/90 backdrop-blur-md text-left shadow-2xl border border-white/60 transition-all sm:my-8 sm:w-full',
        sizeClasses[props.size]
      ].join(' ')
    })

    const handleBackdropClick = () => {
      if (props.closeOnBackdrop) {
        emit('close')
      }
    }

    const handleEscapeKey = (event) => {
      if (event.key === 'Escape' && props.closeOnEscape) {
        emit('close')
      }
    }

    onMounted(() => {
      if (props.isOpen) {
        document.body.style.overflow = 'hidden'
        document.addEventListener('keydown', handleEscapeKey)
      }
    })

    onUnmounted(() => {
      document.body.style.overflow = ''
      document.removeEventListener('keydown', handleEscapeKey)
    })

    return {
      modalClasses,
      handleBackdropClick
    }
  }
}
</script>
