<template>
  <button :class="buttonClasses" :disabled="disabled || loading" :type="type" @click="handleClick">
    <div v-if="loading" class="flex items-center justify-center">
      <div class="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
      <span v-if="loadingText">{{ loadingText }}</span>
      <span v-else>Loading...</span>
    </div>
    <div v-else class="flex items-center justify-center">
      <svg
        v-if="icon && !iconRight"
        :class="iconClasses"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
      >
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" :d="icon" />
      </svg>
      <span v-if="$slots.default || text" :class="textClasses">
        <slot>{{ text }}</slot>
      </span>
      <svg
        v-if="icon && iconRight"
        :class="iconClasses"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
      >
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" :d="icon" />
      </svg>
    </div>
  </button>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'Button',
  props: {
    variant: {
      type: String,
      default: 'primary',
      validator: value =>
        ['primary', 'secondary', 'danger', 'success', 'warning', 'outline'].includes(value)
    },
    size: {
      type: String,
      default: 'md',
      validator: value => ['sm', 'md', 'lg', 'xl'].includes(value)
    },
    type: {
      type: String,
      default: 'button',
      validator: value => ['button', 'submit', 'reset'].includes(value)
    },
    disabled: {
      type: Boolean,
      default: false
    },
    loading: {
      type: Boolean,
      default: false
    },
    loadingText: {
      type: String,
      default: ''
    },
    icon: {
      type: String,
      default: ''
    },
    iconRight: {
      type: Boolean,
      default: false
    },
    text: {
      type: String,
      default: ''
    },
    block: {
      type: Boolean,
      default: false
    }
  },
  emits: ['click'],
  setup(props, { emit }) {
    const sizeClasses = {
      sm: 'px-3 py-1.5 text-sm',
      md: 'px-4 py-2 text-base',
      lg: 'px-6 py-3 text-lg',
      xl: 'px-8 py-4 text-xl'
    }

    const variantClasses = {
      primary:
        'bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white shadow-lg hover:shadow-xl',
      secondary: 'bg-gray-200 hover:bg-gray-300 text-gray-800 border border-gray-300',
      outline:
        'border-2 border-indigo-600 text-indigo-600 hover:bg-indigo-50 hover:border-indigo-700',
      danger: 'bg-red-600 hover:bg-red-700 text-white',
      success: 'bg-green-600 hover:bg-green-700 text-white',
      warning: 'bg-yellow-600 hover:bg-yellow-700 text-white'
    }

    const buttonClasses = computed(() => {
      return [
        'font-medium rounded-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed',
        props.block ? 'w-full' : '',
        props.disabled || props.loading ? '' : 'transform hover:scale-105',
        sizeClasses[props.size],
        variantClasses[props.variant]
      ].join(' ')
    })

    const iconClasses = computed(() => {
      return [
        'h-4 w-4',
        props.size === 'sm' ? 'h-3 w-3' : '',
        props.size === 'lg' ? 'h-5 w-5' : '',
        props.size === 'xl' ? 'h-6 w-6' : '',
        props.iconRight ? 'ml-2' : 'mr-2'
      ].join(' ')
    })

    const textClasses = computed(() => {
      return props.icon && !props.iconRight ? 'ml-1' : ''
    })

    const handleClick = event => {
      if (!props.disabled && !props.loading) {
        emit('click', event)
      }
    }

    return {
      buttonClasses,
      iconClasses,
      textClasses,
      handleClick
    }
  }
}
</script>
