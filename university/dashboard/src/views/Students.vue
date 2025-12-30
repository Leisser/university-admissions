<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Students</h1>
        <p class="text-gray-600">Manage university students</p>
      </div>
      <Button variant="primary" :icon="PlusIcon"> Add Student </Button>
    </div>

    <!-- Stats Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
      <StatsCard title="Total Students" :value="totalStudents" color="blue" :icon="UserGroupIcon" />
      <StatsCard
        title="Active Students"
        :value="activeStudents"
        color="green"
        :icon="CheckCircleIcon"
      />
      <StatsCard
        title="Graduated"
        :value="graduatedStudents"
        color="purple"
        :icon="AcademicCapIcon"
      />
      <StatsCard
        title="Suspended"
        :value="suspendedStudents"
        color="red"
        :icon="ExclamationTriangleIcon"
      />
    </div>

    <!-- Students Table -->
    <Card title="Student List" variant="elevated">
      <div v-if="loading" class="text-center py-8">
        <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600 mx-auto"></div>
        <p class="text-gray-500 mt-2">Loading students...</p>
      </div>

      <div v-else-if="students.length === 0" class="text-center py-8">
        <UserGroupIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
        <p class="text-gray-500">No students found</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Student
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Program
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Status
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Enrollment Date
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Actions
              </th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr v-for="student in students" :key="student.id">
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="flex items-center">
                  <div
                    class="w-10 h-10 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-lg flex items-center justify-center"
                  >
                    <span class="text-white text-sm font-bold">
                      {{ student.user?.first_name?.charAt(0) || 'S' }}
                    </span>
                  </div>
                  <div class="ml-4">
                    <div class="text-sm font-medium text-gray-900">
                      {{ student.user?.first_name }} {{ student.user?.last_name }}
                    </div>
                    <div class="text-sm text-gray-500">
                      {{ student.student_id || student.uni_id }}
                    </div>
                  </div>
                </div>
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm text-gray-900">{{ student.program?.name }}</div>
                <div class="text-sm text-gray-500">Year {{ student.current_year }}</div>
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  :class="getStatusClasses(student.status)"
                  class="px-2 py-1 text-xs font-medium rounded-full"
                >
                  {{ getStatusDisplayName(student.status) }}
                </span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ formatDate(student.created_at) }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                <button class="text-indigo-600 hover:text-indigo-900 mr-3">View</button>
                <button class="text-gray-600 hover:text-gray-900">Edit</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </Card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import StatsCard from '@/components/ui/StatsCard.vue'
import {
  UserGroupIcon,
  PlusIcon,
  CheckCircleIcon,
  AcademicCapIcon,
  ExclamationTriangleIcon
} from '@heroicons/vue/24/outline'

const loading = ref(true)
const students = ref([])
const totalStudents = ref(0)
const activeStudents = ref(0)
const graduatedStudents = ref(0)
const suspendedStudents = ref(0)

const fetchStudents = async () => {
  try {
    loading.value = true

    // Fetch students from API
    const response = await api.get('/admissions/students/')
    students.value = response.data.results || response.data || []

    // Calculate stats
    totalStudents.value = students.value.length
    activeStudents.value = students.value.filter(s => s.status === 'active').length
    graduatedStudents.value = students.value.filter(s => s.status === 'graduated').length
    suspendedStudents.value = students.value.filter(s => s.status === 'suspended').length
  } catch (error) {
    console.error('Error fetching students:', error)
    // Fallback to mock data
    students.value = [
      {
        id: 1,
        user: { first_name: 'John', last_name: 'Doe' },
        student_id: 'ST001',
        program: { name: 'Computer Science' },
        status: 'active',
        current_year: 2,
        created_at: '2024-01-15T10:00:00Z'
      },
      {
        id: 2,
        user: { first_name: 'Jane', last_name: 'Smith' },
        student_id: 'ST002',
        program: { name: 'Business Administration' },
        status: 'active',
        current_year: 1,
        created_at: '2024-08-20T14:30:00Z'
      }
    ]

    totalStudents.value = students.value.length
    activeStudents.value = students.value.filter(s => s.status === 'active').length
    graduatedStudents.value = 0
    suspendedStudents.value = 0
  } finally {
    loading.value = false
  }
}

const getStatusClasses = status => {
  const statusMap = {
    active: 'bg-green-100 text-green-800',
    inactive: 'bg-gray-100 text-gray-800',
    suspended: 'bg-red-100 text-red-800',
    graduated: 'bg-blue-100 text-blue-800',
    withdrawn: 'bg-yellow-100 text-yellow-800'
  }
  return statusMap[status] || 'bg-gray-100 text-gray-800'
}

const getStatusDisplayName = status => {
  const statusMap = {
    active: 'Active',
    inactive: 'Inactive',
    suspended: 'Suspended',
    graduated: 'Graduated',
    withdrawn: 'Withdrawn'
  }
  return statusMap[status] || status
}

const formatDate = dateString => {
  if (!dateString) return 'Unknown'
  return new Date(dateString).toLocaleDateString()
}

onMounted(() => {
  fetchStudents()
})
</script>
