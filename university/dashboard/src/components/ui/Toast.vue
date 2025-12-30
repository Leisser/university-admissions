<template>
  <div v-if="isVisible" :class="toastClasses" role="alert" aria-live="assertive" aria-atomic="true">
    <div class="flex">
      <div class="flex-shrink-0">
        <component :is="iconComponent" :class="iconClasses" />
      </div>
      <div class="ml-3 w-0 flex-1 pt-0.5">
        <p class="text-sm font-medium text-gray-900">
          {{ title }}
        </p>
        <p v-if="message" class="mt-1 text-sm text-gray-500">
          {{ message }}
        </p>
      </div>
      <div class="ml-4 flex-shrink-0 flex">
        <button
          class="bg-white rounded-md inline-flex text-gray-400 hover:text-gray-500 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
          @click="dismiss"
        >
          <span class="sr-only">Close</span>
          <svg class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
            <path
              fill-rule="evenodd"
              d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
              clip-rule="evenodd"
            />
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'

export default {
  name: 'Toast',
  props: {
    type: {
      type: String,
      default: 'info',
      validator: value => ['info', 'success', 'warning', 'error'].includes(value)
    },
    title: {
      type: String,
      required: true
    },
    message: {
      type: String,
      default: ''
    },
    duration: {
      type: Number,
      default: 5000
    },
    autoClose: {
      type: Boolean,
      default: true
    }
  },
  emits: ['close'],
  setup(props, { emit }) {
    const isVisible = ref(true)
    let timeoutId = null

    const toastClasses = computed(() => {
      const baseClasses =
        'max-w-sm w-full bg-white shadow-lg rounded-lg pointer-events-auto ring-1 ring-black ring-opacity-5 overflow-hidden'
      return baseClasses
    })

    const iconClasses = computed(() => {
      const baseClasses = 'h-5 w-5'
      const variantClasses = {
        info: 'text-blue-400',
        success: 'text-green-400',
        warning: 'text-yellow-400',
        error: 'text-red-400'
      }
      return [baseClasses, variantClasses[props.type]].join(' ')
    })

    const iconComponent = computed(() => {
      return 'svg'
    })

    const dismiss = () => {
      isVisible.value = false
      emit('close')
    }

    onMounted(() => {
      if (props.autoClose && props.duration > 0) {
        timeoutId = setTimeout(() => {
          dismiss()
        }, props.duration)
      }
    })

    onUnmounted(() => {
      if (timeoutId) {
        clearTimeout(timeoutId)
      }
    })

    return {
      isVisible,
      toastClasses,
      iconClasses,
      iconComponent,
      dismiss
    }
  }
}
</script>
