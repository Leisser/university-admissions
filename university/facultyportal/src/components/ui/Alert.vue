<template>
  <div :class="alertClasses" role="alert">
    <div class="flex">
      <div class="flex-shrink-0">
        <component :is="iconComponent" :class="iconClasses" />
      </div>
      <div class="ml-3">
        <h3 v-if="title" :class="titleClasses">
          {{ title }}
        </h3>
        <div :class="contentClasses">
          <slot></slot>
        </div>
      </div>
      <div v-if="dismissible" class="ml-auto pl-3">
        <div class="-mx-1.5 -my-1.5">
          <button type="button" :class="closeButtonClasses" @click="$emit('dismiss')">
            <span class="sr-only">Dismiss</span>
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
  </div>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'Alert',
  props: {
    variant: {
      type: String,
      default: 'info',
      validator: value => ['info', 'success', 'warning', 'error'].includes(value)
    },
    title: {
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
    const alertClasses = computed(() => {
      const baseClasses = 'rounded-md p-4'
      const variantClasses = {
        info: 'bg-blue-50 border border-blue-200',
        success: 'bg-green-50 border border-green-200',
        warning: 'bg-yellow-50 border border-yellow-200',
        error: 'bg-red-50 border border-red-200'
      }
      return [baseClasses, variantClasses[props.variant]].join(' ')
    })

    const iconClasses = computed(() => {
      const baseClasses = 'h-5 w-5'
      const variantClasses = {
        info: 'text-blue-400',
        success: 'text-green-400',
        warning: 'text-yellow-400',
        error: 'text-red-400'
      }
      return [baseClasses, variantClasses[props.variant]].join(' ')
    })

    const titleClasses = computed(() => {
      const baseClasses = 'text-sm font-medium'
      const variantClasses = {
        info: 'text-blue-800',
        success: 'text-green-800',
        warning: 'text-yellow-800',
        error: 'text-red-800'
      }
      return [baseClasses, variantClasses[props.variant]].join(' ')
    })

    const contentClasses = computed(() => {
      const baseClasses = 'text-sm'
      const variantClasses = {
        info: 'text-blue-700',
        success: 'text-green-700',
        warning: 'text-yellow-700',
        error: 'text-red-700'
      }
      return [baseClasses, variantClasses[props.variant]].join(' ')
    })

    const closeButtonClasses = computed(() => {
      const baseClasses =
        'inline-flex rounded-md p-1.5 focus:outline-none focus:ring-2 focus:ring-offset-2'
      const variantClasses = {
        info: 'text-blue-500 hover:bg-blue-100 focus:ring-blue-600',
        success: 'text-green-500 hover:bg-green-100 focus:ring-green-600',
        warning: 'text-yellow-500 hover:bg-yellow-100 focus:ring-yellow-600',
        error: 'text-red-500 hover:bg-red-100 focus:ring-red-600'
      }
      return [baseClasses, variantClasses[props.variant]].join(' ')
    })

    const iconComponent = computed(() => {
      const icons = {
        info: 'svg',
        success: 'svg',
        warning: 'svg',
        error: 'svg'
      }
      return icons[props.variant]
    })

    return {
      alertClasses,
      iconClasses,
      titleClasses,
      contentClasses,
      closeButtonClasses,
      iconComponent
    }
  }
}
</script>
