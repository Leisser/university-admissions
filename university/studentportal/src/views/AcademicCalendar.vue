<template>
  <div class="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 p-6">
    <div class="max-w-7xl mx-auto space-y-6">
      <!-- Header -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Academic Calendar</h1>
          <p class="text-gray-600 mt-1">Important dates, deadlines, and academic events</p>
        </div>
        <div class="flex items-center space-x-3">
          <select
            v-model="selectedTermId"
            class="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
          >
            <option value="">All Terms</option>
            <option v-for="term in terms" :key="term.id" :value="term.id">
              {{ term.name }} {{ term.academicYear?.name }}
            </option>
          </select>
          <select
            v-model="selectedEventType"
            class="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
          >
            <option value="">All Event Types</option>
            <option value="orientation">Orientation</option>
            <option value="convocation">Convocation</option>
            <option value="commencement">Commencement</option>
            <option value="graduation">Graduation</option>
            <option value="workshop">Workshop</option>
            <option value="seminar">Seminar</option>
            <option value="conference">Conference</option>
            <option value="meeting">Meeting</option>
            <option value="deadline">Deadline</option>
            <option value="other">Other</option>
          </select>
        </div>
      </div>

      <!-- Stats Cards -->
      <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div class="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm font-medium text-gray-600">Total Events</p>
              <p class="text-2xl font-bold text-gray-900 mt-1">{{ totalEvents }}</p>
            </div>
            <div class="p-3 bg-blue-100 rounded-lg">
              <CalendarIcon class="h-6 w-6 text-blue-600" />
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm font-medium text-gray-600">Upcoming</p>
              <p class="text-2xl font-bold text-indigo-600 mt-1">{{ upcomingEvents }}</p>
            </div>
            <div class="p-3 bg-indigo-100 rounded-lg">
              <ClockIcon class="h-6 w-6 text-indigo-600" />
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm font-medium text-gray-600">This Month</p>
              <p class="text-2xl font-bold text-green-600 mt-1">{{ thisMonthEvents }}</p>
            </div>
            <div class="p-3 bg-green-100 rounded-lg">
              <CalendarDaysIcon class="h-6 w-6 text-green-600" />
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm font-medium text-gray-600">Deadlines</p>
              <p class="text-2xl font-bold text-red-600 mt-1">{{ deadlineEvents }}</p>
            </div>
            <div class="p-3 bg-red-100 rounded-lg">
              <ExclamationTriangleIcon class="h-6 w-6 text-red-600" />
            </div>
          </div>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="bg-white rounded-xl shadow-sm p-12 border border-gray-200">
        <div class="flex flex-col items-center justify-center">
          <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
          <p class="mt-4 text-gray-600">Loading academic events...</p>
        </div>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="bg-white rounded-xl shadow-sm p-12 border border-red-200">
        <div class="flex flex-col items-center justify-center text-center">
          <ExclamationTriangleIcon class="h-12 w-12 text-red-500 mb-4" />
          <h3 class="text-lg font-semibold text-gray-900 mb-2">Failed to Load Events</h3>
          <p class="text-gray-600 mb-4">{{ error.message }}</p>
          <button
            @click="refetch"
            class="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
          >
            Try Again
          </button>
        </div>
      </div>

      <!-- Events List -->
      <div v-else-if="events.length > 0" class="space-y-4">
        <div
          v-for="event in events"
          :key="event.id"
          class="bg-white rounded-xl shadow-sm p-6 border border-gray-200 hover:shadow-md transition-shadow"
        >
          <div class="flex items-start justify-between">
            <div class="flex items-start space-x-4 flex-1">
              <div :class="[
                'p-3 rounded-lg',
                getEventIconBg(event.eventType)
              ]">
                <component :is="getEventIcon(event.eventType)" :class="[
                  'h-6 w-6',
                  getEventIconColor(event.eventType)
                ]" />
              </div>

              <div class="flex-1">
                <div class="flex items-center space-x-2 mb-2">
                  <h3 class="text-lg font-semibold text-gray-900">{{ event.title }}</h3>
                  <span :class="[
                    'px-2 py-1 rounded-full text-xs font-medium',
                    getEventTypeBadgeClass(event.eventType)
                  ]">
                    {{ formatEventType(event.eventType) }}
                  </span>
                </div>

                <p v-if="event.description" class="text-gray-700 mb-3">{{ event.description }}</p>

                <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-3">
                  <div class="flex items-center space-x-2 text-sm text-gray-600">
                    <CalendarIcon class="h-4 w-4" />
                    <span>{{ formatEventDate(event) }}</span>
                  </div>
                  <div v-if="event.location" class="flex items-center space-x-2 text-sm text-gray-600">
                    <MapPinIcon class="h-4 w-4" />
                    <span>{{ event.location }}</span>
                  </div>
                  <div v-if="event.academicTerm" class="flex items-center space-x-2 text-sm text-gray-600">
                    <AcademicCapIcon class="h-4 w-4" />
                    <span>{{ event.academicTerm.name }} {{ event.academicTerm.academicYear?.name }}</span>
                  </div>
                  <div v-if="event.organizer" class="flex items-center space-x-2 text-sm text-gray-600">
                    <UserIcon class="h-4 w-4" />
                    <span>{{ event.organizer.firstName }} {{ event.organizer.lastName }}</span>
                  </div>
                </div>

                <div v-if="event.registrationRequired" class="mt-3 p-3 bg-blue-50 border border-blue-200 rounded-lg">
                  <div class="flex items-center justify-between">
                    <div class="flex items-center space-x-2 text-sm text-blue-700">
                      <InformationCircleIcon class="h-5 w-5" />
                      <span>Registration Required</span>
                      <span v-if="event.registrationDeadline" class="text-xs">
                        (Deadline: {{ formatDate(event.registrationDeadline) }})
                      </span>
                    </div>
                    <div v-if="event.maxParticipants" class="text-xs text-blue-600">
                      {{ event.currentParticipants || 0 }} / {{ event.maxParticipants }} registered
                    </div>
                  </div>
                </div>

                <div v-if="event.contactEmail || event.contactPhone" class="mt-3 flex items-center space-x-4 text-xs text-gray-500">
                  <span v-if="event.contactEmail" class="flex items-center space-x-1">
                    <EnvelopeIcon class="h-4 w-4" />
                    <span>{{ event.contactEmail }}</span>
                  </span>
                  <span v-if="event.contactPhone" class="flex items-center space-x-1">
                    <PhoneIcon class="h-4 w-4" />
                    <span>{{ event.contactPhone }}</span>
                  </span>
                </div>
              </div>
            </div>

            <div v-if="isUpcoming(event)" class="ml-4">
              <div class="px-3 py-1 bg-green-100 text-green-700 text-xs font-medium rounded-full">
                Upcoming
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="bg-white rounded-xl shadow-sm p-12 border border-gray-200">
        <div class="flex flex-col items-center justify-center text-center">
          <CalendarIcon class="h-16 w-16 text-gray-400 mb-4" />
          <h3 class="text-lg font-semibold text-gray-900 mb-2">No Events Found</h3>
          <p class="text-gray-600">There are no academic events scheduled at this time.</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { useQuery } from '@vue/apollo-composable'
import { useToast } from 'vue-toastification'
import {
  CalendarIcon,
  CalendarDaysIcon,
  ClockIcon,
  ExclamationTriangleIcon,
  AcademicCapIcon,
  MapPinIcon,
  UserIcon,
  InformationCircleIcon,
  EnvelopeIcon,
  PhoneIcon,
  SparklesIcon,
  MegaphoneIcon,
  TrophyIcon,
  PresentationChartLineIcon,
  BeakerIcon,
  UsersIcon,
} from '@heroicons/vue/24/outline'
import { GET_ACADEMIC_EVENTS, GET_ALL_ACADEMIC_TERMS } from '@/graphql/queries'

export default {
  name: 'AcademicCalendar',
  components: {
    CalendarIcon,
    CalendarDaysIcon,
    ClockIcon,
    ExclamationTriangleIcon,
    AcademicCapIcon,
    MapPinIcon,
    UserIcon,
    InformationCircleIcon,
    EnvelopeIcon,
    PhoneIcon,
    SparklesIcon,
    MegaphoneIcon,
    TrophyIcon,
    PresentationChartLineIcon,
    BeakerIcon,
    UsersIcon,
  },
  setup() {
    const toast = useToast()

    // State
    const selectedTermId = ref('')
    const selectedEventType = ref('')

    // GraphQL Queries
    const { result: termsResult } = useQuery(GET_ALL_ACADEMIC_TERMS)
    const terms = computed(() => termsResult.value?.allAcademicTerms || [])

    const { result, loading, error, refetch } = useQuery(
      GET_ACADEMIC_EVENTS,
      () => ({
        termId: selectedTermId.value || null,
        eventType: selectedEventType.value || null,
      }),
      { fetchPolicy: 'cache-and-network' }
    )

    const events = computed(() => result.value?.academicEvents || [])

    // Computed Stats
    const totalEvents = computed(() => events.value.length)

    const upcomingEvents = computed(() => {
      const now = new Date()
      return events.value.filter(e => new Date(e.startDate) > now).length
    })

    const thisMonthEvents = computed(() => {
      const now = new Date()
      const startOfMonth = new Date(now.getFullYear(), now.getMonth(), 1)
      const endOfMonth = new Date(now.getFullYear(), now.getMonth() + 1, 0)
      return events.value.filter(e => {
        const eventDate = new Date(e.startDate)
        return eventDate >= startOfMonth && eventDate <= endOfMonth
      }).length
    })

    const deadlineEvents = computed(() => {
      return events.value.filter(e => e.eventType === 'deadline').length
    })

    // Methods
    const getEventIcon = (eventType) => {
      const icons = {
        'orientation': SparklesIcon,
        'convocation': MegaphoneIcon,
        'commencement': TrophyIcon,
        'graduation': AcademicCapIcon,
        'workshop': PresentationChartLineIcon,
        'seminar': BeakerIcon,
        'conference': UsersIcon,
        'meeting': UsersIcon,
        'deadline': ExclamationTriangleIcon,
        'other': CalendarIcon,
      }
      return icons[eventType] || CalendarIcon
    }

    const getEventIconBg = (eventType) => {
      const backgrounds = {
        'orientation': 'bg-purple-100',
        'convocation': 'bg-blue-100',
        'commencement': 'bg-yellow-100',
        'graduation': 'bg-green-100',
        'workshop': 'bg-indigo-100',
        'seminar': 'bg-pink-100',
        'conference': 'bg-cyan-100',
        'meeting': 'bg-gray-100',
        'deadline': 'bg-red-100',
        'other': 'bg-gray-100',
      }
      return backgrounds[eventType] || 'bg-gray-100'
    }

    const getEventIconColor = (eventType) => {
      const colors = {
        'orientation': 'text-purple-600',
        'convocation': 'text-blue-600',
        'commencement': 'text-yellow-600',
        'graduation': 'text-green-600',
        'workshop': 'text-indigo-600',
        'seminar': 'text-pink-600',
        'conference': 'text-cyan-600',
        'meeting': 'text-gray-600',
        'deadline': 'text-red-600',
        'other': 'text-gray-600',
      }
      return colors[eventType] || 'text-gray-600'
    }

    const getEventTypeBadgeClass = (eventType) => {
      const classes = {
        'orientation': 'bg-purple-100 text-purple-700',
        'convocation': 'bg-blue-100 text-blue-700',
        'commencement': 'bg-yellow-100 text-yellow-700',
        'graduation': 'bg-green-100 text-green-700',
        'workshop': 'bg-indigo-100 text-indigo-700',
        'seminar': 'bg-pink-100 text-pink-700',
        'conference': 'bg-cyan-100 text-cyan-700',
        'meeting': 'bg-gray-100 text-gray-700',
        'deadline': 'bg-red-100 text-red-700',
        'other': 'bg-gray-100 text-gray-700',
      }
      return classes[eventType] || 'bg-gray-100 text-gray-700'
    }

    const formatEventType = (eventType) => {
      return eventType.charAt(0).toUpperCase() + eventType.slice(1)
    }

    const formatEventDate = (event) => {
      const startDate = new Date(event.startDate)
      const endDate = event.endDate ? new Date(event.endDate) : null

      const options = { year: 'numeric', month: 'long', day: 'numeric' }
      const startStr = startDate.toLocaleDateString('en-US', options)

      if (event.isAllDay) {
        if (endDate && endDate.getTime() !== startDate.getTime()) {
          const endStr = endDate.toLocaleDateString('en-US', options)
          return `${startStr} - ${endStr} (All Day)`
        }
        return `${startStr} (All Day)`
      }

      if (event.startTime) {
        const timeStr = event.startTime.substring(0, 5) // HH:MM
        if (endDate && event.endTime) {
          const endTimeStr = event.endTime.substring(0, 5)
          return `${startStr} ${timeStr} - ${endTimeStr}`
        }
        return `${startStr} at ${timeStr}`
      }

      return startStr
    }

    const formatDate = (date) => {
      if (!date) return 'N/A'
      const d = new Date(date)
      const options = { year: 'numeric', month: 'short', day: 'numeric' }
      return d.toLocaleDateString('en-US', options)
    }

    const isUpcoming = (event) => {
      const now = new Date()
      const eventDate = new Date(event.startDate)
      return eventDate > now
    }

    // Watch for filter changes
    watch([selectedTermId, selectedEventType], () => {
      refetch()
    })

    return {
      loading,
      error,
      selectedTermId,
      selectedEventType,
      terms,
      events,
      totalEvents,
      upcomingEvents,
      thisMonthEvents,
      deadlineEvents,
      getEventIcon,
      getEventIconBg,
      getEventIconColor,
      getEventTypeBadgeClass,
      formatEventType,
      formatEventDate,
      formatDate,
      isUpcoming,
      refetch,
    }
  }
}
</script>

