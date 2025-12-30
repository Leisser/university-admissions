<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">My Class Schedule</h1>
        <p class="text-gray-600">View your weekly class schedule</p>
      </div>
      <div class="flex items-center space-x-3">
        <Select
          v-model="selectedTermId"
          :options="termOptions"
          placeholder="Select Term"
          size="sm"
        />
        <Button variant="outline" size="sm" @click="exportSchedule">
          <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
          Export
        </Button>
        <Button variant="outline" size="sm" @click="printSchedule">
          <PrinterIcon class="h-4 w-4 mr-2" />
          Print
        </Button>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="flex justify-center items-center py-12">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="bg-red-50 border border-red-200 rounded-lg p-4">
      <div class="flex items-center">
        <ExclamationTriangleIcon class="h-5 w-5 text-red-600 mr-2" />
        <div>
          <h4 class="text-sm font-medium text-red-800">Error Loading Schedule</h4>
          <p class="text-sm text-red-700">{{ error.message }}</p>
        </div>
      </div>
    </div>

    <!-- Schedule Content -->
    <div v-else class="space-y-6">
      <!-- Schedule Stats -->
      <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-primary-100 rounded-lg">
                <AcademicCapIcon class="h-6 w-6 text-primary-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Total Courses</p>
                <p class="text-2xl font-bold text-gray-900">{{ totalCourses }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-success-100 rounded-lg">
                <ClockIcon class="h-6 w-6 text-success-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Weekly Hours</p>
                <p class="text-2xl font-bold text-gray-900">{{ weeklyHours }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-warning-100 rounded-lg">
                <CalendarIcon class="h-6 w-6 text-warning-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Class Days</p>
                <p class="text-2xl font-bold text-gray-900">{{ classDays }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-info-100 rounded-lg">
                <MapPinIcon class="h-6 w-6 text-info-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Locations</p>
                <p class="text-2xl font-bold text-gray-900">{{ uniqueLocations }}</p>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Weekly Schedule Grid -->
      <Card v-if="schedule">
        <div class="p-6">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">Weekly Schedule</h2>
          
          <!-- Schedule Grid -->
          <div class="overflow-x-auto">
            <div class="min-w-full">
              <!-- Header Row -->
              <div class="grid grid-cols-6 gap-2 mb-2">
                <div class="text-xs font-medium text-gray-500 text-center">Time</div>
                <div
                  v-for="day in weekDays"
                  :key="day.value"
                  class="text-xs font-medium text-gray-700 text-center py-2 bg-gray-50 rounded-lg"
                >
                  {{ day.label }}
                </div>
              </div>

              <!-- Time Slots -->
              <div class="space-y-1">
                <div
                  v-for="timeSlot in timeSlots"
                  :key="timeSlot"
                  class="grid grid-cols-6 gap-2"
                >
                  <!-- Time Label -->
                  <div class="text-xs text-gray-500 text-right pr-2 py-2">
                    {{ timeSlot }}
                  </div>

                  <!-- Day Cells -->
                  <div
                    v-for="day in weekDays"
                    :key="`${day.value}-${timeSlot}`"
                    class="relative min-h-[60px] border border-gray-200 rounded-lg p-1"
                  >
                    <!-- Classes in this time slot -->
                    <div
                      v-for="classItem in getClassesForSlot(day.value, timeSlot)"
                      :key="classItem.id"
                      :class="[
                        'absolute inset-0 p-2 rounded-lg text-xs cursor-pointer',
                        'hover:shadow-lg transition-shadow duration-200',
                        getClassColor(classItem)
                      ]"
                      @click="showClassDetails(classItem)"
                    >
                      <div class="font-semibold truncate">{{ classItem.course.code }}</div>
                      <div class="truncate text-xs opacity-90">{{ classItem.room }}</div>
                      <div class="text-xs opacity-75">{{ classItem.time }}</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </Card>

      <!-- Course List View -->
      <Card>
        <div class="p-6">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">Course Details</h2>
          <div class="space-y-3">
            <div
              v-for="enrollment in schedule?.enrollments || []"
              :key="enrollment.id"
              class="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200"
            >
              <div class="flex items-start justify-between">
                <div class="flex-1">
                  <h3 class="text-lg font-medium text-gray-900">
                    {{ enrollment.section.course.code }} - {{ enrollment.section.course.title }}
                  </h3>
                  <p class="text-sm text-gray-600">
                    Section {{ enrollment.section.sectionNumber }} • {{ enrollment.section.course.credits }} Credits
                  </p>

                  <!-- Meeting Times -->
                  <div class="mt-2 space-y-1">
                    <div
                      v-for="meeting in enrollment.section.meetingPatterns"
                      :key="meeting.id"
                      class="flex items-center text-sm text-gray-600"
                    >
                      <CalendarIcon class="h-4 w-4 mr-2" />
                      <span>{{ getDayName(meeting.dayOfWeek) }}</span>
                      <span class="mx-2">•</span>
                      <ClockIcon class="h-4 w-4 mr-2" />
                      <span>{{ formatTime(meeting.startTime) }} - {{ formatTime(meeting.endTime) }}</span>
                      <span class="mx-2">•</span>
                      <MapPinIcon class="h-4 w-4 mr-2" />
                      <span>{{ getRoomLocation(meeting.roomAssignment) }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </Card>

      <!-- Empty State -->
      <div v-if="!schedule || schedule.enrollments.length === 0" class="text-center py-12">
        <CalendarIcon class="h-16 w-16 text-gray-400 mx-auto mb-4" />
        <h3 class="text-lg font-medium text-gray-900 mb-2">No Schedule Available</h3>
        <p class="text-gray-600 mb-6">You don't have any classes scheduled for this term.</p>
        <Button variant="primary" @click="$router.push('/courses')">
          Browse Courses
        </Button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { useQuery } from '@vue/apollo-composable'
import { useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'
import { GET_MY_SCHEDULE, GET_ALL_TERMS } from '@/graphql/queries'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Select from '@/components/ui/Select.vue'
import {
  AcademicCapIcon,
  ClockIcon,
  CalendarIcon,
  MapPinIcon,
  ExclamationTriangleIcon,
  ArrowDownTrayIcon,
  PrinterIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'MySchedule',
  components: {
    Card,
    Button,
    Select,
    AcademicCapIcon,
    ClockIcon,
    CalendarIcon,
    MapPinIcon,
    ExclamationTriangleIcon,
    ArrowDownTrayIcon,
    PrinterIcon
  },
  setup() {
    const router = useRouter()
    const toast = useToast()
    const selectedTermId = ref(null)

    // Fetch all terms for dropdown
    const { result: termsResult } = useQuery(GET_ALL_TERMS)

    const termOptions = computed(() => {
      if (!termsResult.value?.allAcademicTerms) {
        return [{ value: null, label: 'Current Term' }]
      }
      return termsResult.value.allAcademicTerms.map(term => ({
        value: term.id,
        label: `${term.name} (${term.termType})`
      }))
    })

    // Fetch schedule
    const { result, loading, error, refetch } = useQuery(
      GET_MY_SCHEDULE,
      () => ({
        termId: selectedTermId.value
      }),
      {
        fetchPolicy: 'cache-and-network'
      }
    )

    const schedule = computed(() => {
      return result.value?.mySchedule
    })

    // Week days
    const weekDays = [
      { value: 'monday', label: 'Monday' },
      { value: 'tuesday', label: 'Tuesday' },
      { value: 'wednesday', label: 'Wednesday' },
      { value: 'thursday', label: 'Thursday' },
      { value: 'friday', label: 'Friday' }
    ]

    // Time slots (8 AM to 6 PM)
    const timeSlots = [
      '08:00', '09:00', '10:00', '11:00', '12:00',
      '13:00', '14:00', '15:00', '16:00', '17:00', '18:00'
    ]

    // Computed stats
    const totalCourses = computed(() => {
      return schedule.value?.enrollments?.length || 0
    })

    const weeklyHours = computed(() => {
      if (!schedule.value?.enrollments) return 0

      let totalMinutes = 0
      schedule.value.enrollments.forEach(enrollment => {
        enrollment.section.meetingPatterns.forEach(meeting => {
          const start = parseTime(meeting.startTime)
          const end = parseTime(meeting.endTime)
          totalMinutes += (end - start)
        })
      })

      return (totalMinutes / 60).toFixed(1)
    })

    const classDays = computed(() => {
      if (!schedule.value?.enrollments) return 0

      const days = new Set()
      schedule.value.enrollments.forEach(enrollment => {
        enrollment.section.meetingPatterns.forEach(meeting => {
          days.add(meeting.dayOfWeek)
        })
      })

      return days.size
    })

    const uniqueLocations = computed(() => {
      if (!schedule.value?.enrollments) return 0

      const locations = new Set()
      schedule.value.enrollments.forEach(enrollment => {
        enrollment.section.meetingPatterns.forEach(meeting => {
          if (meeting.roomAssignment?.room?.building) {
            locations.add(meeting.roomAssignment.room.building.name)
          }
        })
      })

      return locations.size
    })

    // Helper functions
    const parseTime = (timeString) => {
      if (!timeString) return 0
      const [hours, minutes] = timeString.split(':').map(Number)
      return hours * 60 + minutes
    }

    const formatTime = (timeString) => {
      if (!timeString) return 'TBA'
      const [hours, minutes] = timeString.split(':')
      const hour = parseInt(hours)
      const ampm = hour >= 12 ? 'PM' : 'AM'
      const displayHour = hour > 12 ? hour - 12 : hour === 0 ? 12 : hour
      return `${displayHour}:${minutes} ${ampm}`
    }

    const getDayName = (day) => {
      const dayMap = {
        'monday': 'Monday',
        'tuesday': 'Tuesday',
        'wednesday': 'Wednesday',
        'thursday': 'Thursday',
        'friday': 'Friday',
        'saturday': 'Saturday',
        'sunday': 'Sunday'
      }
      return dayMap[day?.toLowerCase()] || day
    }

    const getRoomLocation = (roomAssignment) => {
      if (!roomAssignment?.room) return 'TBA'
      const room = roomAssignment.room
      return `${room.building?.name || 'Building'} ${room.roomNumber}`
    }

    const getClassesForSlot = (day, timeSlot) => {
      if (!schedule.value?.enrollments) return []

      const classes = []
      const slotTime = parseTime(timeSlot)

      schedule.value.enrollments.forEach(enrollment => {
        enrollment.section.meetingPatterns.forEach(meeting => {
          if (meeting.dayOfWeek?.toLowerCase() === day) {
            const startTime = parseTime(meeting.startTime)
            const endTime = parseTime(meeting.endTime)

            if (startTime <= slotTime && endTime > slotTime) {
              classes.push({
                id: `${enrollment.id}-${meeting.id}`,
                course: enrollment.section.course,
                room: getRoomLocation(meeting.roomAssignment),
                time: `${formatTime(meeting.startTime)} - ${formatTime(meeting.endTime)}`,
                meeting: meeting
              })
            }
          }
        })
      })

      return classes
    }

    const getClassColor = (classItem) => {
      const colors = [
        'bg-blue-100 text-blue-800 border-blue-300',
        'bg-green-100 text-green-800 border-green-300',
        'bg-purple-100 text-purple-800 border-purple-300',
        'bg-pink-100 text-pink-800 border-pink-300',
        'bg-indigo-100 text-indigo-800 border-indigo-300',
        'bg-yellow-100 text-yellow-800 border-yellow-300'
      ]
      const index = classItem.course.code.charCodeAt(0) % colors.length
      return colors[index]
    }

    const showClassDetails = (classItem) => {
      toast.info(`${classItem.course.code} - ${classItem.course.title}`)
    }

    const exportSchedule = () => {
      toast.info('Export functionality coming soon!')
    }

    const printSchedule = () => {
      window.print()
    }

    // Refetch when term changes
    watch(selectedTermId, () => {
      refetch()
    })

    return {
      selectedTermId,
      termOptions,
      loading,
      error,
      schedule,
      weekDays,
      timeSlots,
      totalCourses,
      weeklyHours,
      classDays,
      uniqueLocations,
      formatTime,
      getDayName,
      getRoomLocation,
      getClassesForSlot,
      getClassColor,
      showClassDetails,
      exportSchedule,
      printSchedule
    }
  }
}
</script>

