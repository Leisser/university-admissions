<template>
  <div
    v-if="isVisible"
    :class="[
      'fixed top-4 right-4 z-50 max-w-sm w-full bg-white shadow-lg rounded-lg pointer-events-auto ring-1 ring-black ring-opacity-5 overflow-hidden',
      'transform transition-all duration-300 ease-in-out',
      isVisible ? 'translate-x-0 opacity-100' : 'translate-x-full opacity-0'
    ]"
  >
    <div class="p-4">
      <div class="flex items-start">
        <div class="flex-shrink-0">
          <component :is="iconComponent" :class="iconClasses" />
        </div>
        <div class="ml-3 w-0 flex-1 pt-0.5">
          <p :class="titleClasses">
            {{ title }}
          </p>
          <p v-if="message" :class="messageClasses">
            {{ message }}
          </p>
        </div>
        <div class="ml-4 flex-shrink-0 flex">
          <button
            class="bg-white rounded-md inline-flex text-gray-400 hover:text-gray-500 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
            @click="dismiss"
          >
            <span class="sr-only">Close</span>
            <XMarkIcon class="h-5 w-5" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import {
  CheckCircleIcon,
  ExclamationTriangleIcon,
  XCircleIcon,
  InformationCircleIcon,
  XMarkIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'Toast',
  props: {
    variant: {
      type: String,
      default: 'info',
      validator: (value) => ['success', 'warning', 'error', 'info'].includes(value)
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
    persistent: {
      type: Boolean,
      default: false
    }
  },
  emits: ['dismiss'],
  setup(props, { emit }) {
    const isVisible = ref(false)
    let timeoutId = null

    const iconComponent = computed(() => {
      const icons = {
        success: CheckCircleIcon,
        warning: ExclamationTriangleIcon,
        error: XCircleIcon,
        info: InformationCircleIcon
      }
      return icons[props.variant] || InformationCircleIcon
    })

    const iconClasses = computed(() => {
      const classes = {
        success: 'h-5 w-5 text-success-400',
        warning: 'h-5 w-5 text-warning-400',
        error: 'h-5 w-5 text-error-400',
        info: 'h-5 w-5 text-info-400'
      }
      return classes[props.variant] || classes.info
    })

    const titleClasses = computed(() => {
      const classes = {
        success: 'text-sm font-medium text-success-900',
        warning: 'text-sm font-medium text-warning-900',
        error: 'text-sm font-medium text-error-900',
        info: 'text-sm font-medium text-info-900'
      }
      return classes[props.variant] || classes.info
    })

    const messageClasses = computed(() => {
      const classes = {
        success: 'mt-1 text-sm text-success-700',
        warning: 'mt-1 text-sm text-warning-700',
        error: 'mt-1 text-sm text-error-700',
        info: 'mt-1 text-sm text-info-700'
      }
      return classes[props.variant] || classes.info
    })

    const dismiss = () => {
      isVisible.value = false
      if (timeoutId) {
        clearTimeout(timeoutId)
        timeoutId = null
      }
      emit('dismiss')
    }

    const show = () => {
      isVisible.value = true
      if (!props.persistent && props.duration > 0) {
        timeoutId = setTimeout(() => {
          dismiss()
        }, props.duration)
      }
    }

    onMounted(() => {
      show()
    })

    onUnmounted(() => {
      if (timeoutId) {
        clearTimeout(timeoutId)
      }
    })

    return {
      isVisible,
      iconComponent,
      iconClasses,
      titleClasses,
      messageClasses,
      dismiss
    }
  }
}
</script>