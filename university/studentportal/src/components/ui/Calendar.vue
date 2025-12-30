<template>
  <div class="w-full">
    <div class="flex items-center justify-between mb-4">
      <h3 class="text-lg font-medium text-gray-900">{{ currentMonthYear }}</h3>
      <div class="flex items-center space-x-2">
        <button
          @click="previousMonth"
          class="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors duration-200"
        >
          <ChevronLeftIcon class="h-5 w-5" />
        </button>
        <button
          @click="nextMonth"
          class="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors duration-200"
        >
          <ChevronRightIcon class="h-5 w-5" />
        </button>
      </div>
    </div>

    <div class="grid grid-cols-7 gap-px bg-gray-200 rounded-lg overflow-hidden">
      <!-- Day headers -->
      <div
        v-for="day in dayHeaders"
        :key="day"
        class="bg-gray-50 px-3 py-2 text-center text-sm font-medium text-gray-500"
      >
        {{ day }}
      </div>

      <!-- Calendar days -->
      <div
        v-for="day in calendarDays"
        :key="day.date"
        :class="[
          'bg-white px-3 py-2 text-center text-sm cursor-pointer hover:bg-gray-50 transition-colors duration-200',
          {
            'text-gray-400': !day.isCurrentMonth,
            'text-gray-900': day.isCurrentMonth && !day.isToday,
            'bg-primary-50 text-primary-600 font-semibold': day.isToday,
            'bg-primary-100 text-primary-700': day.isSelected,
            'bg-success-50 text-success-700': day.hasEvents
          }
        ]"
        @click="selectDate(day)"
      >
        <div class="flex flex-col items-center">
          <span>{{ day.day }}</span>
          <div v-if="day.hasEvents" class="w-1 h-1 bg-success-500 rounded-full mt-1"></div>
        </div>
      </div>
    </div>

    <!-- Events for selected date -->
    <div v-if="selectedDate && selectedDateEvents.length > 0" class="mt-4">
      <h4 class="text-sm font-medium text-gray-900 mb-2">
        Events for {{ formatSelectedDate(selectedDate) }}
      </h4>
      <div class="space-y-2">
        <div
          v-for="event in selectedDateEvents"
          :key="event.id"
          class="p-3 bg-gray-50 rounded-lg"
        >
          <div class="flex items-center justify-between">
            <div>
              <h5 class="text-sm font-medium text-gray-900">{{ event.title }}</h5>
              <p class="text-xs text-gray-500">{{ event.time }}</p>
            </div>
            <Badge :variant="getEventVariant(event.type)">
              {{ event.type }}
            </Badge>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { ChevronLeftIcon, ChevronRightIcon } from '@heroicons/vue/24/outline'
import Badge from './Badge.vue'

export default {
  name: 'Calendar',
  components: {
    ChevronLeftIcon,
    ChevronRightIcon,
    Badge
  },
  props: {
    events: {
      type: Array,
      default: () => []
    },
    initialDate: {
      type: Date,
      default: () => new Date()
    }
  },
  emits: ['date-selected', 'month-changed'],
  setup(props, { emit }) {
    const currentDate = ref(new Date(props.initialDate))
    const selectedDate = ref(null)

    const dayHeaders = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']

    const currentMonthYear = computed(() => {
      return currentDate.value.toLocaleDateString('en-US', {
        month: 'long',
        year: 'numeric'
      })
    })

    const calendarDays = computed(() => {
      const year = currentDate.value.getFullYear()
      const month = currentDate.value.getMonth()
      
      // First day of the month
      const firstDay = new Date(year, month, 1)
      const lastDay = new Date(year, month + 1, 0)
      
      // Start from the first Sunday of the week containing the first day
      const startDate = new Date(firstDay)
      startDate.setDate(startDate.getDate() - firstDay.getDay())
      
      const days = []
      const today = new Date()
      
      for (let i = 0; i < 42; i++) {
        const date = new Date(startDate)
        date.setDate(startDate.getDate() + i)
        
        const day = {
          date: date.toISOString().split('T')[0],
          day: date.getDate(),
          isCurrentMonth: date.getMonth() === month,
          isToday: date.toDateString() === today.toDateString(),
          isSelected: selectedDate.value && date.toDateString() === selectedDate.value.toDateString(),
          hasEvents: hasEventsForDate(date)
        }
        
        days.push(day)
      }
      
      return days
    })

    const selectedDateEvents = computed(() => {
      if (!selectedDate.value) return []
      
      const dateStr = selectedDate.value.toISOString().split('T')[0]
      return props.events.filter(event => {
        const eventDate = new Date(event.date).toISOString().split('T')[0]
        return eventDate === dateStr
      })
    })

    const hasEventsForDate = (date) => {
      const dateStr = date.toISOString().split('T')[0]
      return props.events.some(event => {
        const eventDate = new Date(event.date).toISOString().split('T')[0]
        return eventDate === dateStr
      })
    }

    const selectDate = (day) => {
      if (day.isCurrentMonth) {
        selectedDate.value = new Date(day.date)
        emit('date-selected', selectedDate.value)
      }
    }

    const previousMonth = () => {
      currentDate.value = new Date(currentDate.value.getFullYear(), currentDate.value.getMonth() - 1, 1)
      emit('month-changed', currentDate.value)
    }

    const nextMonth = () => {
      currentDate.value = new Date(currentDate.value.getFullYear(), currentDate.value.getMonth() + 1, 1)
      emit('month-changed', currentDate.value)
    }

    const formatSelectedDate = (date) => {
      return date.toLocaleDateString('en-US', {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    }

    const getEventVariant = (type) => {
      const variants = {
        exam: 'error',
        assignment: 'warning',
        class: 'primary',
        event: 'info',
        deadline: 'error'
      }
      return variants[type] || 'secondary'
    }

    onMounted(() => {
      // Set initial selected date to today
      selectedDate.value = new Date()
    })

    return {
      currentDate,
      selectedDate,
      dayHeaders,
      currentMonthYear,
      calendarDays,
      selectedDateEvents,
      selectDate,
      previousMonth,
      nextMonth,
      formatSelectedDate,
      getEventVariant
    }
  }
}
</script>