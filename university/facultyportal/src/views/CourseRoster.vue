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
      <p class="text-gray-500">Loading roster...</p>
    </div>

    <div v-else>
      <!-- Course Info -->
      <div class="card bg-gradient-to-r from-blue-500 to-indigo-600 text-white">
        <h1 class="text-2xl font-bold mb-2">Course Roster</h1>
        <p v-if="roster.length > 0" class="text-lg">
          {{ roster[0].section.course.code }} - {{ roster[0].section.course.title }}
        </p>
        <p class="text-sm opacity-90 mt-1">{{ roster.length }} students enrolled</p>
      </div>

      <!-- Search and Filter -->
      <div class="card">
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search by name or student ID..."
          class="input"
        />
      </div>

      <!-- Roster Table -->
      <div class="card">
        <div v-if="filteredRoster.length === 0" class="text-center py-8">
          <p class="text-gray-500">No students found</p>
        </div>
        <div v-else class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Student ID
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Name
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Email
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Enrollment Date
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Grade
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
              </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
              <tr v-for="enrollment in filteredRoster" :key="enrollment.id" class="hover:bg-gray-50">
                <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  {{ enrollment.student.studentId }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {{ enrollment.student.user.firstName }} {{ enrollment.student.user.lastName }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                  {{ enrollment.student.user.email }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                  {{ formatDate(enrollment.enrollmentDate) }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {{ enrollment.grade || '-' }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <span
                    class="px-2 py-1 text-xs font-semibold rounded-full"
                    :class="{
                      'bg-green-100 text-green-800': enrollment.status === 'ENROLLED',
                      'bg-red-100 text-red-800': enrollment.status === 'DROPPED',
                      'bg-blue-100 text-blue-800': enrollment.status === 'COMPLETED'
                    }"
                  >
                    {{ enrollment.status }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Export Options -->
      <div class="card">
        <h3 class="text-lg font-semibold text-gray-900 mb-4">Export Options</h3>
        <div class="flex space-x-3">
          <button @click="exportToCSV" class="btn btn-secondary">
            Export to CSV
          </button>
          <button @click="printRoster" class="btn btn-secondary">
            Print Roster
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useQuery } from '@vue/apollo-composable'
import { GET_SECTION_ROSTER } from '@/graphql/queries'

const route = useRoute()
const sectionId = ref(route.params.sectionId)

const searchQuery = ref('')

const { result, loading } = useQuery(GET_SECTION_ROSTER, () => ({ sectionId: sectionId.value }), {
  enabled: () => !!sectionId.value
})

const roster = computed(() => result.value?.sectionRoster || [])

const filteredRoster = computed(() => {
  if (!searchQuery.value) return roster.value
  
  const query = searchQuery.value.toLowerCase()
  return roster.value.filter(enrollment => {
    const fullName = `${enrollment.student.user.firstName} ${enrollment.student.user.lastName}`.toLowerCase()
    const studentId = enrollment.student.studentId.toLowerCase()
    return fullName.includes(query) || studentId.includes(query)
  })
})

const formatDate = (dateString) => {
  if (!dateString) return 'N/A'
  return new Date(dateString).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' })
}

const exportToCSV = () => {
  const headers = ['Student ID', 'First Name', 'Last Name', 'Email', 'Enrollment Date', 'Grade', 'Status']
  const rows = filteredRoster.value.map(e => [
    e.student.studentId,
    e.student.user.firstName,
    e.student.user.lastName,
    e.student.user.email,
    formatDate(e.enrollmentDate),
    e.grade || '',
    e.status
  ])
  
  const csvContent = [headers, ...rows].map(row => row.join(',')).join('\n')
  const blob = new Blob([csvContent], { type: 'text/csv' })
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'course-roster.csv'
  a.click()
}

const printRoster = () => {
  window.print()
}
</script>

