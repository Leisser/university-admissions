<template>
  <div
    class="hover:shadow-lg hover:scale-105 transition-all duration-200 p-6 group rounded-xl"
    :style="glassmorphismStyle"
  >
    <div class="flex items-center justify-between">
      <div class="flex-1">
        <p class="text-sm font-medium text-gray-600 mb-1">{{ title }}</p>
        <p class="text-3xl font-bold text-gray-900">{{ value }}</p>
        <div v-if="change !== undefined" class="flex items-center mt-2">
          <div :class="changeClasses" class="flex items-center space-x-1">
            <component :is="changeIcon" class="h-4 w-4" />
            <span class="text-sm font-medium">{{ Math.abs(change) }}%</span>
          </div>
          <span class="text-sm text-gray-500 ml-2">{{ changeLabel }}</span>
        </div>
      </div>
      <div
        :class="iconContainerClasses"
        class="w-12 h-12 rounded-xl flex items-center justify-center group-hover:scale-110 transition-transform duration-200 shadow-lg"
      >
        <component :is="icon" class="h-6 w-6 text-white" />
      </div>
    </div>

    <div v-if="trend" class="mt-4 pt-4 border-t border-gray-200/50">
      <div class="flex items-center justify-between text-sm">
        <span class="text-gray-600">Trend</span>
        <div class="flex items-center space-x-1">
          <div class="w-2 h-2 bg-green-400 rounded-full"></div>
          <span class="text-gray-900 font-medium">{{ trend }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'
import { ArrowUpIcon, ArrowDownIcon, MinusIcon } from '@heroicons/vue/24/outline'

export default {
  name: 'StatsCard',
  props: {
    title: {
      type: String,
      required: true
    },
    value: {
      type: [String, Number],
      required: true
    },
    change: {
      type: Number,
      default: undefined
    },
    changeLabel: {
      type: String,
      default: 'vs last period'
    },
    icon: {
      type: [String, Object, Function],
      required: true
    },
    color: {
      type: String,
      default: 'indigo',
      validator: value =>
        ['indigo', 'blue', 'green', 'yellow', 'red', 'purple', 'pink'].includes(value)
    },
    trend: {
      type: String,
      default: ''
    }
  },
  setup(props) {
    const changeClasses = computed(() => {
      if (props.change === undefined) return ''

      if (props.change > 0) {
        return 'text-green-600 bg-green-50 px-2 py-1 rounded-lg'
      } else if (props.change < 0) {
        return 'text-red-600 bg-red-50 px-2 py-1 rounded-lg'
      } else {
        return 'text-gray-600 bg-gray-50 px-2 py-1 rounded-lg'
      }
    })

    const changeIcon = computed(() => {
      if (props.change === undefined) return MinusIcon

      if (props.change > 0) {
        return ArrowUpIcon
      } else if (props.change < 0) {
        return ArrowDownIcon
      } else {
        return MinusIcon
      }
    })

    const iconContainerClasses = computed(() => {
      const colorMap = {
        indigo: 'bg-gradient-to-br from-indigo-500 to-indigo-600',
        blue: 'bg-gradient-to-br from-blue-500 to-blue-600',
        green: 'bg-gradient-to-br from-green-500 to-green-600',
        yellow: 'bg-gradient-to-br from-yellow-500 to-yellow-600',
        red: 'bg-gradient-to-br from-red-500 to-red-600',
        purple: 'bg-gradient-to-br from-purple-500 to-purple-600',
        pink: 'bg-gradient-to-br from-pink-500 to-pink-600'
      }

      return colorMap[props.color] || colorMap.indigo
    })

    const glassmorphismStyle = {
      borderRadius: '10px',
      border: '2px solid rgba(255, 255, 255, 0.60)',
      background:
        'linear-gradient(97deg, rgba(239, 239, 239, 0.52) 0%, rgba(239, 239, 239, 0.09) 95.92%)',
      boxShadow: '0 4px 4px 0 rgba(0, 0, 0, 0.25)',
      backdropFilter: 'blur(2px)'
    }

    return {
      changeClasses,
      changeIcon,
      iconContainerClasses,
      glassmorphismStyle
    }
  }
}
</script>
