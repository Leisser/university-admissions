<template>
  <div class="space-y-6">
    <div class="flex items-center space-x-4">
      <router-link to="/teaching-assignments" class="text-blue-600 hover:text-blue-800">
        ← Back to Assignments
      </router-link>
    </div>

    <div v-if="!sectionId" class="text-center py-12">
      <p class="text-red-500">No section ID provided. Please navigate from Teaching Assignments.</p>
      <router-link to="/teaching-assignments" class="btn btn-primary mt-4">
        Go to Teaching Assignments
      </router-link>
    </div>

    <div v-else-if="loading" class="text-center py-12">
      <p class="text-gray-500">Loading attendance...</p>
    </div>

    <div v-else>
      <!-- Course Info -->
      <div class="card bg-gradient-to-r from-purple-500 to-pink-600 text-white">
        <h1 class="text-2xl font-bold mb-2">Attendance Tracking</h1>
        <p v-if="roster.length > 0" class="text-lg">
          {{ roster[0].section.course.code }} - {{ roster[0].section.course.title }}
        </p>
      </div>

      <!-- Date Selection -->
      <div class="card">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label class="label">Select Date</label>
            <input v-model="selectedDate" type="date" class="input" />
          </div>
          <div>
            <label class="label">Session Type</label>
            <select v-model="sessionType" class="input">
              <option value="lecture">Lecture</option>
              <option value="lab">Lab</option>
              <option value="discussion">Discussion</option>
              <option value="exam">Exam</option>
            </select>
          </div>
        </div>
      </div>

      <!-- Success Message -->
      <div v-if="successMessage" class="bg-green-50 border border-green-200 rounded-md p-4">
        <p class="text-sm text-green-800">{{ successMessage }}</p>
      </div>

      <!-- Attendance Table -->
      <div class="card">
        <div class="flex justify-between items-center mb-4">
          <div>
            <h3 class="text-lg font-semibold text-gray-900">Mark Attendance</h3>
            <p class="text-sm text-gray-600">{{ selectedDate || 'Select a date' }}</p>
          </div>
          <div class="flex space-x-2">
            <button @click="markAllPresent" class="btn btn-success text-sm">
              Mark All Present
            </button>
            <button @click="markAllAbsent" class="btn btn-danger text-sm">
              Mark All Absent
            </button>
          </div>
        </div>

        <div v-if="roster.length === 0" class="text-center py-8">
          <p class="text-gray-500">No students enrolled</p>
        </div>

        <div v-else class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Student
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Student ID
                </th>
                <th class="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Notes
                </th>
              </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
              <tr v-for="enrollment in roster" :key="enrollment.id" class="hover:bg-gray-50">
                <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  {{ enrollment.student.user.firstName }} {{ enrollment.student.user.lastName }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                  {{ enrollment.student.studentId }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-center">
                  <div class="flex justify-center space-x-2">
                    <button
                      @click="setAttendance(enrollment.id, 'present')"
                      :class="[
                        'px-3 py-1 text-xs font-semibold rounded-full transition-colors',
                        attendanceData[enrollment.id] === 'present'
                          ? 'bg-green-600 text-white'
                          : 'bg-gray-200 text-gray-700 hover:bg-green-100'
                      ]"
                    >
                      Present
                    </button>
                    <button
                      @click="setAttendance(enrollment.id, 'absent')"
                      :class="[
                        'px-3 py-1 text-xs font-semibold rounded-full transition-colors',
                        attendanceData[enrollment.id] === 'absent'
                          ? 'bg-red-600 text-white'
                          : 'bg-gray-200 text-gray-700 hover:bg-red-100'
                      ]"
                    >
                      Absent
                    </button>
                    <button
                      @click="setAttendance(enrollment.id, 'late')"
                      :class="[
                        'px-3 py-1 text-xs font-semibold rounded-full transition-colors',
                        attendanceData[enrollment.id] === 'late'
                          ? 'bg-yellow-600 text-white'
                          : 'bg-gray-200 text-gray-700 hover:bg-yellow-100'
                      ]"
                    >
                      Late
                    </button>
                    <button
                      @click="setAttendance(enrollment.id, 'excused')"
                      :class="[
                        'px-3 py-1 text-xs font-semibold rounded-full transition-colors',
                        attendanceData[enrollment.id] === 'excused'
                          ? 'bg-blue-600 text-white'
                          : 'bg-gray-200 text-gray-700 hover:bg-blue-100'
                      ]"
                    >
                      Excused
                    </button>
                  </div>
                </td>
                <td class="px-6 py-4">
                  <input
                    v-model="attendanceNotes[enrollment.id]"
                    type="text"
                    placeholder="Optional notes"
                    class="input text-sm"
                  />
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Save Button -->
      <div class="card">
        <div class="flex justify-between items-center">
          <div>
            <h3 class="text-lg font-semibold text-gray-900">Save Attendance</h3>
            <p class="text-sm text-gray-600">
              {{ Object.values(attendanceData).filter(v => v).length }} / {{ roster.length }} students marked
            </p>
          </div>
          <button @click="saveAttendance" :disabled="!selectedDate || saving" class="btn btn-primary">
            {{ saving ? 'Saving...' : 'Save Attendance' }}
          </button>
        </div>
      </div>

      <!-- Attendance Summary -->
      <div class="card">
        <h3 class="text-lg font-semibold text-gray-900 mb-4">Attendance Summary</h3>
        <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div class="text-center p-4 bg-green-50 rounded-lg">
            <p class="text-2xl font-bold text-green-600">{{ countStatus('present') }}</p>
            <p class="text-sm text-gray-600">Present</p>
          </div>
          <div class="text-center p-4 bg-red-50 rounded-lg">
            <p class="text-2xl font-bold text-red-600">{{ countStatus('absent') }}</p>
            <p class="text-sm text-gray-600">Absent</p>
          </div>
          <div class="text-center p-4 bg-yellow-50 rounded-lg">
            <p class="text-2xl font-bold text-yellow-600">{{ countStatus('late') }}</p>
            <p class="text-sm text-gray-600">Late</p>
          </div>
          <div class="text-center p-4 bg-blue-50 rounded-lg">
            <p class="text-2xl font-bold text-blue-600">{{ countStatus('excused') }}</p>
            <p class="text-sm text-gray-600">Excused</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useQuery } from '@vue/apollo-composable'
import { GET_SECTION_ROSTER } from '@/graphql/queries'

const route = useRoute()
const sectionId = ref(route.params.sectionId)

const selectedDate = ref(new Date().toISOString().split('T')[0])
const sessionType = ref('lecture')
const successMessage = ref('')
const saving = ref(false)

const { result, loading } = useQuery(GET_SECTION_ROSTER, () => ({ sectionId: sectionId.value }), {
  enabled: () => !!sectionId.value
})

const roster = computed(() => result.value?.sectionRoster || [])

const attendanceData = reactive({})
const attendanceNotes = reactive({})

const setAttendance = (enrollmentId, status) => {
  attendanceData[enrollmentId] = status
}

const markAllPresent = () => {
  roster.value.forEach(enrollment => {
    attendanceData[enrollment.id] = 'present'
  })
}

const markAllAbsent = () => {
  roster.value.forEach(enrollment => {
    attendanceData[enrollment.id] = 'absent'
  })
}

const countStatus = (status) => {
  return Object.values(attendanceData).filter(v => v === status).length
}

const saveAttendance = async () => {
  saving.value = true
  successMessage.value = ''

  // Simulate API call (replace with actual mutation when backend is ready)
  await new Promise(resolve => setTimeout(resolve, 1000))

  saving.value = false
  successMessage.value = `Attendance saved for ${selectedDate.value}`
}
</script>

