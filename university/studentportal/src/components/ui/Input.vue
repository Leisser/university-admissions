<template>
  <div class="form-group">
    <label v-if="label" :for="inputId" class="form-label">
      {{ label }}
      <span v-if="required" class="text-error-500 ml-1">*</span>
    </label>
    
    <div class="relative">
      <div v-if="iconLeft" class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
        <component :is="iconLeft" class="h-5 w-5 text-gray-400" />
      </div>
      
      <input
        :id="inputId"
        :type="type"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :readonly="readonly"
        :maxlength="maxlength"
        :min="min"
        :max="max"
        :step="step"
        :class="inputClasses"
        @input="handleInput"
        @blur="handleBlur"
        @focus="handleFocus"
        @keyup.enter="handleEnter"
      />
      
      <div v-if="iconRight" class="absolute inset-y-0 right-0 pr-3 flex items-center">
        <component :is="iconRight" class="h-5 w-5 text-gray-400" />
      </div>
      
      <div v-if="showPasswordToggle && type === 'password'" class="absolute inset-y-0 right-0 pr-3 flex items-center">
        <button
          type="button"
          class="text-gray-400 hover:text-gray-600 focus:outline-none"
          @click="togglePasswordVisibility"
        >
          <EyeIcon v-if="!showPassword" class="h-5 w-5" />
          <EyeSlashIcon v-else class="h-5 w-5" />
        </button>
      </div>
    </div>
    
    <div v-if="helpText && !error" class="form-help">
      {{ helpText }}
    </div>
    
    <div v-if="error" class="form-error">
      {{ error }}
    </div>
    
    <div v-if="maxlength && showCharCount" class="text-xs text-gray-500 mt-1 text-right">
      {{ (modelValue || '').length }}/{{ maxlength }}
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { EyeIcon, EyeSlashIcon } from '@heroicons/vue/24/outline'

export default {
  name: 'Input',
  components: {
    EyeIcon,
    EyeSlashIcon
  },
  props: {
    modelValue: {
      type: [String, Number],
      default: ''
    },
    type: {
      type: String,
      default: 'text'
    },
    label: {
      type: String,
      default: ''
    },
    placeholder: {
      type: String,
      default: ''
    },
    error: {
      type: String,
      default: ''
    },
    helpText: {
      type: String,
      default: ''
    },
    required: {
      type: Boolean,
      default: false
    },
    disabled: {
      type: Boolean,
      default: false
    },
    readonly: {
      type: Boolean,
      default: false
    },
    maxlength: {
      type: Number,
      default: null
    },
    min: {
      type: [String, Number],
      default: null
    },
    max: {
      type: [String, Number],
      default: null
    },
    step: {
      type: [String, Number],
      default: null
    },
    iconLeft: {
      type: [String, Object],
      default: null
    },
    iconRight: {
      type: [String, Object],
      default: null
    },
    showPasswordToggle: {
      type: Boolean,
      default: false
    },
    showCharCount: {
      type: Boolean,
      default: false
    }
  },
  emits: ['update:modelValue', 'blur', 'focus', 'enter'],
  setup(props, { emit }) {
    const showPassword = ref(false)
    const currentType = ref(props.type)

    const inputId = computed(() => `input-${Math.random().toString(36).substr(2, 9)}`)

    const inputClasses = computed(() => {
      return [
        'w-full px-4 py-3 border rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-all duration-200 text-gray-900 placeholder-gray-500 backdrop-blur-sm',
        props.error ? 'border-red-500/50 bg-red-50/50 shadow-red-200' : 'border-white/60 bg-white/50 hover:border-white/80 hover:bg-white/70 shadow-md hover:shadow-lg',
        props.iconLeft ? 'pl-10' : '',
        (props.iconRight || (props.showPasswordToggle && props.type === 'password')) ? 'pr-10' : '',
        props.disabled ? 'bg-gray-100/50 cursor-not-allowed text-gray-500' : '',
        props.readonly ? 'bg-gray-50/50 text-gray-700' : ''
      ].join(' ')
    })

    const handleInput = (event) => {
      emit('update:modelValue', event.target.value)
    }

    const handleBlur = (event) => {
      emit('blur', event)
    }

    const handleFocus = (event) => {
      emit('focus', event)
    }

    const handleEnter = (event) => {
      emit('enter', event)
    }

    const togglePasswordVisibility = () => {
      showPassword.value = !showPassword.value
      currentType.value = showPassword.value ? 'text' : 'password'
    }

    return {
      inputId,
      inputClasses,
      showPassword,
      currentType,
      handleInput,
      handleBlur,
      handleFocus,
      handleEnter,
      togglePasswordVisibility
    }
  }
}
</script>
