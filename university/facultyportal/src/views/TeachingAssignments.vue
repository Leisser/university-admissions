<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">My Teaching Assignments</h1>
        <p class="text-gray-600">View and manage your course sections</p>
      </div>
      <div>
        <select v-model="selectedTermId" class="input">
          <option value="">All Terms</option>
          <option v-for="term in terms" :key="term.id" :value="term.id">
            {{ term.name }}
          </option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="text-center py-12">
      <p class="text-gray-500">Loading assignments...</p>
    </div>

    <div v-else-if="assignments.length === 0" class="card text-center py-12">
      <p class="text-gray-500">No teaching assignments found</p>
    </div>

    <div v-else class="space-y-4">
      <div
        v-for="assignment in assignments"
        :key="assignment.id"
        class="card hover:shadow-md transition-shadow"
      >
        <div class="flex justify-between items-start mb-4">
          <div>
            <h2 class="text-xl font-semibold text-gray-900">
              {{ assignment.section.course.code }} - {{ assignment.section.course.title }}
            </h2>
            <p class="text-sm text-gray-600">
              {{ assignment.section.course.department.name }}
            </p>
          </div>
          <span
            class="px-3 py-1 text-xs font-semibold rounded-full"
            :class="{
              'bg-green-100 text-green-800': assignment.section.status === 'ACTIVE',
              'bg-blue-100 text-blue-800': assignment.section.status === 'SCHEDULED',
              'bg-gray-100 text-gray-800': assignment.section.status === 'COMPLETED'
            }"
          >
            {{ assignment.section.status }}
          </span>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
          <div>
            <p class="text-sm text-gray-500">Section</p>
            <p class="font-medium">{{ assignment.section.sectionNumber }}</p>
          </div>
          <div>
            <p class="text-sm text-gray-500">CRN</p>
            <p class="font-medium">{{ assignment.section.crn }}</p>
          </div>
          <div>
            <p class="text-sm text-gray-500">Term</p>
            <p class="font-medium">{{ assignment.section.term.name }}</p>
          </div>
          <div>
            <p class="text-sm text-gray-500">Credits</p>
            <p class="font-medium">{{ assignment.section.course.credits }}</p>
          </div>
          <div>
            <p class="text-sm text-gray-500">Enrollment</p>
            <p class="font-medium">
              {{ assignment.section.enrollmentCount }}/{{ assignment.section.capacity }}
              <span v-if="assignment.section.waitlistCount > 0" class="text-orange-600">
                ({{ assignment.section.waitlistCount }} waitlisted)
              </span>
            </p>
          </div>
          <div>
            <p class="text-sm text-gray-500">Delivery Mode</p>
            <p class="font-medium">{{ assignment.section.deliveryMode }}</p>
          </div>
        </div>

        <!-- Meeting Patterns -->
        <div v-if="assignment.section.meetingPatterns && assignment.section.meetingPatterns.length > 0" class="mb-4">
          <p class="text-sm text-gray-500 mb-2">Schedule</p>
          <div class="space-y-1">
            <div
              v-for="pattern in assignment.section.meetingPatterns"
              :key="pattern.id"
              class="text-sm"
            >
              <span class="font-medium">{{ pattern.dayOfWeek }}</span>
              {{ formatTime(pattern.startTime) }} - {{ formatTime(pattern.endTime) }}
              <span v-if="pattern.roomAssignment?.room" class="text-gray-600">
                | {{ pattern.roomAssignment.room.building.code }} {{ pattern.roomAssignment.room.roomNumber }}
              </span>
            </div>
          </div>
        </div>

        <!-- Actions -->
        <div class="flex space-x-3 pt-4 border-t border-gray-200">
          <router-link
            :to="`/course-roster/${assignment.section.id}`"
            class="btn btn-secondary text-sm"
          >
            View Roster
          </router-link>
          <router-link
            :to="`/grade-submission/${assignment.section.id}`"
            class="btn btn-primary text-sm"
          >
            Submit Grades
          </router-link>
          <router-link
            :to="`/attendance/${assignment.section.id}`"
            class="btn btn-secondary text-sm"
          >
            Attendance
          </router-link>
          <router-link
            :to="`/course-materials/${assignment.section.id}`"
            class="btn btn-secondary text-sm"
          >
            Materials
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useQuery } from '@vue/apollo-composable'
import { GET_MY_TEACHING_ASSIGNMENTS, GET_ALL_ACADEMIC_TERMS } from '@/graphql/queries'

const selectedTermId = ref('')

const { result: termsResult } = useQuery(GET_ALL_ACADEMIC_TERMS)
const { result, loading, refetch } = useQuery(GET_MY_TEACHING_ASSIGNMENTS, () => ({
  termId: selectedTermId.value || null
}))

const terms = computed(() => termsResult.value?.allAcademicTerms || [])
const assignments = computed(() => result.value?.myTeachingAssignments || [])

watch(selectedTermId, () => {
  refetch()
})

const formatTime = (timeString) => {
  if (!timeString) return 'N/A'
  return new Date(`2000-01-01T${timeString}`).toLocaleTimeString('en-US', {
    hour: 'numeric',
    minute: '2-digit',
    hour12: true
  })
}
</script>

