<template>
  <div
    :class="[
      'rounded-md p-4',
      variantClasses
    ]"
  >
    <div class="flex">
      <div class="flex-shrink-0">
        <component :is="iconComponent" :class="iconClasses" />
      </div>
      <div class="ml-3">
        <h3 v-if="title" :class="titleClasses">
          {{ title }}
        </h3>
        <div :class="messageClasses">
          <slot>{{ message }}</slot>
        </div>
      </div>
      <div v-if="dismissible" class="ml-auto pl-3">
        <div class="-mx-1.5 -my-1.5">
          <button
            type="button"
            :class="[
              'inline-flex rounded-md p-1.5 focus:outline-none focus:ring-2 focus:ring-offset-2',
              dismissButtonClasses
            ]"
            @click="$emit('dismiss')"
          >
            <span class="sr-only">Dismiss</span>
            <XMarkIcon class="h-5 w-5" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'
import {
  CheckCircleIcon,
  ExclamationTriangleIcon,
  XCircleIcon,
  InformationCircleIcon,
  XMarkIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'Alert',
  props: {
    variant: {
      type: String,
      default: 'info',
      validator: (value) => ['success', 'warning', 'error', 'info'].includes(value)
    },
    title: {
      type: String,
      default: ''
    },
    message: {
      type: String,
      default: ''
    },
    dismissible: {
      type: Boolean,
      default: false
    }
  },
  emits: ['dismiss'],
  setup(props) {
    const iconComponent = computed(() => {
      const icons = {
        success: CheckCircleIcon,
        warning: ExclamationTriangleIcon,
        error: XCircleIcon,
        info: InformationCircleIcon
      }
      return icons[props.variant] || InformationCircleIcon
    })

    const variantClasses = computed(() => {
      const variants = {
        success: 'bg-success-50 border border-success-200',
        warning: 'bg-warning-50 border border-warning-200',
        error: 'bg-error-50 border border-error-200',
        info: 'bg-info-50 border border-info-200'
      }
      return variants[props.variant] || variants.info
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
        success: 'text-sm font-medium text-success-800',
        warning: 'text-sm font-medium text-warning-800',
        error: 'text-sm font-medium text-error-800',
        info: 'text-sm font-medium text-info-800'
      }
      return classes[props.variant] || classes.info
    })

    const messageClasses = computed(() => {
      const classes = {
        success: 'text-sm text-success-700',
        warning: 'text-sm text-warning-700',
        error: 'text-sm text-error-700',
        info: 'text-sm text-info-700'
      }
      return classes[props.variant] || classes.info
    })

    const dismissButtonClasses = computed(() => {
      const classes = {
        success: 'text-success-500 hover:bg-success-100 focus:ring-success-600',
        warning: 'text-warning-500 hover:bg-warning-100 focus:ring-warning-600',
        error: 'text-error-500 hover:bg-error-100 focus:ring-error-600',
        info: 'text-info-500 hover:bg-info-100 focus:ring-info-600'
      }
      return classes[props.variant] || classes.info
    })

    return {
      iconComponent,
      variantClasses,
      iconClasses,
      titleClasses,
      messageClasses,
      dismissButtonClasses
    }
  }
}
</script>