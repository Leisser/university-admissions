<template>
  <div class="form-group">
    <label v-if="label" :for="selectId" class="form-label">
      {{ label }}
      <span v-if="required" class="text-error-500 ml-1">*</span>
    </label>
    
    <div class="relative">
      <select
        :id="selectId"
        :value="modelValue"
        :disabled="disabled"
        :class="selectClasses"
        @change="handleChange"
        @blur="handleBlur"
        @focus="handleFocus"
      >
        <option v-if="placeholder" value="" disabled>
          {{ placeholder }}
        </option>
        <option
          v-for="option in options"
          :key="getOptionValue(option)"
          :value="getOptionValue(option)"
        >
          {{ getOptionLabel(option) }}
        </option>
      </select>
      
      <div class="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none">
        <ChevronDownIcon class="h-5 w-5 text-gray-400" />
      </div>
    </div>
    
    <div v-if="helpText && !error" class="form-help">
      {{ helpText }}
    </div>
    
    <div v-if="error" class="form-error">
      {{ error }}
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'
import { ChevronDownIcon } from '@heroicons/vue/24/outline'

export default {
  name: 'Select',
  components: {
    ChevronDownIcon
  },
  props: {
    modelValue: {
      type: [String, Number],
      default: ''
    },
    label: {
      type: String,
      default: ''
    },
    placeholder: {
      type: String,
      default: ''
    },
    options: {
      type: Array,
      default: () => []
    },
    optionValue: {
      type: String,
      default: 'value'
    },
    optionLabel: {
      type: String,
      default: 'label'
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
    }
  },
  emits: ['update:modelValue', 'change', 'blur', 'focus'],
  setup(props, { emit }) {
    const selectId = computed(() => `select-${Math.random().toString(36).substr(2, 9)}`)

    const selectClasses = computed(() => {
      return [
        'w-full px-4 py-3 border rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-all duration-200 text-gray-900 backdrop-blur-sm appearance-none pr-10',
        props.error ? 'border-red-500/50 bg-red-50/50 shadow-red-200' : 'border-white/60 bg-white/50 hover:border-white/80 hover:bg-white/70 shadow-md hover:shadow-lg',
        props.disabled ? 'bg-gray-100/50 cursor-not-allowed text-gray-500' : 'cursor-pointer'
      ].join(' ')
    })

    const getOptionValue = (option) => {
      if (typeof option === 'object') {
        return option[props.optionValue]
      }
      return option
    }

    const getOptionLabel = (option) => {
      if (typeof option === 'object') {
        return option[props.optionLabel]
      }
      return option
    }

    const handleChange = (event) => {
      const value = event.target.value
      emit('update:modelValue', value)
      emit('change', value)
    }

    const handleBlur = (event) => {
      emit('blur', event)
    }

    const handleFocus = (event) => {
      emit('focus', event)
    }

    return {
      selectId,
      selectClasses,
      getOptionValue,
      getOptionLabel,
      handleChange,
      handleBlur,
      handleFocus
    }
  }
}
</script>
