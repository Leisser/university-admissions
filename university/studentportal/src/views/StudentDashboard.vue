<template>
  <StudentLayout>
    <div class="space-y-6">
      <!-- Welcome Section -->
      <div class="bg-gradient-to-r from-success-600 to-success-800 rounded-xl p-6 text-white">
        <div class="flex items-center justify-between">
          <div>
            <h1 class="text-2xl font-bold">Welcome, {{ userFullName }}!</h1>
            <p class="text-success-100 mt-1">
              {{ activeAccount?.university?.name }} • Student ID: {{ studentId }}
            </p>
            <p class="text-success-200 text-sm mt-2">
              {{ currentSemester }} • {{ academicYear }}
            </p>
          </div>
          <div class="hidden md:block">
            <div class="h-16 w-16 bg-white bg-opacity-20 rounded-full flex items-center justify-center">
              <AcademicCapIcon class="h-8 w-8 text-white" />
            </div>
          </div>
        </div>
      </div>

      <!-- Quick Stats -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-primary-100 rounded-lg">
                <DocumentTextIcon class="h-6 w-6 text-primary-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Total Applications</p>
                <p class="text-2xl font-bold text-gray-900">{{ appStats.total_applications }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-success-100 rounded-lg">
                <CheckCircleIcon class="h-6 w-6 text-success-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Accepted</p>
                <p class="text-2xl font-bold text-gray-900">{{ appStats.accepted }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-warning-100 rounded-lg">
                <ClockIcon class="h-6 w-6 text-warning-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Pending Review</p>
                <p class="text-2xl font-bold text-gray-900">{{ appStats.pending_review }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-info-100 rounded-lg">
                <DocumentIcon class="h-6 w-6 text-info-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Documents</p>
                <p class="text-2xl font-bold text-gray-900">{{ appStats.documents }}</p>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Main Content Grid -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <!-- Current Courses -->
        <div class="lg:col-span-2">
          <Card>
            <div class="card-header">
              <div class="flex items-center justify-between">
                <h3 class="text-lg font-semibold text-gray-900">Current Courses</h3>
                <router-link
                  to="/courses"
                  class="text-sm text-primary-600 hover:text-primary-500 font-medium"
                >
                  View all
                </router-link>
              </div>
            </div>
            <div class="card-body">
              <div v-if="currentCourses.length === 0" class="text-center py-8">
                <BookOpenIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p class="text-gray-500">No courses enrolled this semester</p>
              </div>
              <div v-else class="space-y-4">
                <div
                  v-for="course in currentCourses"
                  :key="course.id"
                  class="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200"
                >
                  <div class="flex items-center">
                    <div class="p-2 bg-primary-100 rounded-lg">
                      <BookOpenIcon class="h-5 w-5 text-primary-600" />
                    </div>
                    <div class="ml-4">
                      <h4 class="text-sm font-medium text-gray-900">{{ course.name }}</h4>
                      <p class="text-sm text-gray-500">{{ course.code }} • {{ course.credits }} Credits</p>
                      <p class="text-xs text-gray-400">{{ course.instructor }}</p>
                    </div>
                  </div>
                  <div class="flex items-center space-x-3">
                    <Badge :variant="getCourseStatusVariant(course.status)">
                      {{ course.status }}
                    </Badge>
                    <router-link
                      :to="`/courses/${course.id}`"
                      class="text-primary-600 hover:text-primary-500"
                    >
                      <ChevronRightIcon class="h-5 w-5" />
                    </router-link>
                  </div>
                </div>
              </div>
            </div>
          </Card>
        </div>

        <!-- Quick Actions & Upcoming Events -->
        <div class="space-y-6">
          <!-- Quick Actions -->
          <Card>
            <div class="card-header">
              <h3 class="text-lg font-semibold text-gray-900">Quick Actions</h3>
            </div>
            <div class="card-body">
              <div class="space-y-3">
                <router-link
                  to="/courses"
                  class="flex items-center p-3 text-sm text-gray-700 hover:bg-gray-50 rounded-lg transition-colors duration-200"
                >
                  <BookOpenIcon class="h-5 w-5 mr-3 text-primary-600" />
                  View Courses
                </router-link>
                <router-link
                  to="/grades"
                  class="flex items-center p-3 text-sm text-gray-700 hover:bg-gray-50 rounded-lg transition-colors duration-200"
                >
                  <ChartBarIcon class="h-5 w-5 mr-3 text-primary-600" />
                  View Grades
                </router-link>
                <router-link
                  to="/schedule"
                  class="flex items-center p-3 text-sm text-gray-700 hover:bg-gray-50 rounded-lg transition-colors duration-200"
                >
                  <CalendarIcon class="h-5 w-5 mr-3 text-primary-600" />
                  Class Schedule
                </router-link>
                <router-link
                  to="/library"
                  class="flex items-center p-3 text-sm text-gray-700 hover:bg-gray-50 rounded-lg transition-colors duration-200"
                >
                  <LibraryIcon class="h-5 w-5 mr-3 text-primary-600" />
                  Library
                </router-link>
                <router-link
                  to="/finance"
                  class="flex items-center p-3 text-sm text-gray-700 hover:bg-gray-50 rounded-lg transition-colors duration-200"
                >
                  <CreditCardIcon class="h-5 w-5 mr-3 text-primary-600" />
                  Finance
                </router-link>
              </div>
            </div>
          </Card>

          <!-- Upcoming Events -->
          <Card>
            <div class="card-header">
              <div class="flex items-center justify-between">
                <h3 class="text-lg font-semibold text-gray-900">Upcoming Events</h3>
                <router-link
                  to="/events"
                  class="text-sm text-primary-600 hover:text-primary-500 font-medium"
                >
                  View all
                </router-link>
              </div>
            </div>
            <div class="card-body">
              <div v-if="upcomingEvents.length === 0" class="text-center py-4">
                <CalendarIcon class="h-8 w-8 text-gray-400 mx-auto mb-2" />
                <p class="text-sm text-gray-500">No upcoming events</p>
              </div>
              <div v-else class="space-y-3">
                <div
                  v-for="event in upcomingEvents"
                  :key="event.id"
                  class="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg"
                >
                  <div class="flex-shrink-0">
                    <div :class="[
                      'h-2 w-2 rounded-full mt-2',
                      event.type === 'exam' ? 'bg-error-500' :
                      event.type === 'assignment' ? 'bg-warning-500' :
                      event.type === 'class' ? 'bg-primary-500' : 'bg-info-500'
                    ]"></div>
                  </div>
                  <div class="flex-1 min-w-0">
                    <p class="text-sm font-medium text-gray-900">{{ event.title }}</p>
                    <p class="text-sm text-gray-500">{{ event.description }}</p>
                    <p class="text-xs text-gray-400 mt-1">{{ formatDate(event.date) }}</p>
                  </div>
                </div>
              </div>
            </div>
          </Card>
        </div>
      </div>

      <!-- Recent Grades -->
      <Card>
        <div class="card-header">
          <div class="flex items-center justify-between">
            <h3 class="text-lg font-semibold text-gray-900">Recent Grades</h3>
            <router-link
              to="/grades"
              class="text-sm text-primary-600 hover:text-primary-500 font-medium"
            >
              View all
            </router-link>
          </div>
        </div>
        <div class="card-body">
          <div v-if="recentGrades.length === 0" class="text-center py-8">
            <ChartBarIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p class="text-gray-500">No grades available yet</p>
          </div>
          <div v-else class="overflow-x-auto">
            <table class="min-w-full divide-y divide-gray-200">
              <thead class="bg-gray-50">
                <tr>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Course
                  </th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Assignment
                  </th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Grade
                  </th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Date
                  </th>
                </tr>
              </thead>
              <tbody class="bg-white divide-y divide-gray-200">
                <tr v-for="grade in recentGrades" :key="grade.id">
                  <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    {{ grade.course }}
                  </td>
                  <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {{ grade.assignment }}
                  </td>
                  <td class="px-6 py-4 whitespace-nowrap">
                    <Badge :variant="getGradeVariant(grade.grade)">
                      {{ grade.grade }}
                    </Badge>
                  </td>
                  <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {{ formatDate(grade.date) }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </Card>
    </div>
  </StudentLayout>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import {
  AcademicCapIcon,
  BookOpenIcon,
  ChartBarIcon,
  ClockIcon,
  CalendarIcon,
  LibraryIcon,
  CreditCardIcon,
  ChevronRightIcon,
  DocumentTextIcon,
  CheckCircleIcon,
  DocumentIcon
} from '@heroicons/vue/24/outline'

import StudentLayout from '@/layouts/StudentLayout.vue'
import Card from '@/components/ui/Card.vue'
import Badge from '@/components/ui/Badge.vue'
import api from '@/services/api'

export default {
  name: 'StudentDashboard',
  components: {
    AcademicCapIcon,
    BookOpenIcon,
    ChartBarIcon,
    ClockIcon,
    CalendarIcon,
    LibraryIcon,
    CreditCardIcon,
    ChevronRightIcon,
    DocumentTextIcon,
    CheckCircleIcon,
    DocumentIcon,
    StudentLayout,
    Card,
    Badge
  },
  setup() {
    const authStore = useAuthStore()

    // State
    const loading = ref(false)
    const stats = ref({
      currentCourses: 0,
      gpa: 0.0,
      creditsEarned: 0,
      totalCredits: 0,
      nextExam: 'N/A'
    })

    const currentCourses = ref([])
    const upcomingEvents = ref([])
    const recentGrades = ref([])
    const appStats = ref({
      total_applications: 0,
      accepted: 0,
      pending_review: 0,
      documents: 0
    })

    // Computed
    const userFullName = computed(() => authStore.userFullName)
    const activeAccount = computed(() => authStore.activeAccount)
    const studentId = computed(() => activeAccount.value?.student_id || 'ST24001')
    const currentSemester = computed(() => 'Fall 2024')
    const academicYear = computed(() => '2024/2025')

    // Methods
    const fetchStudentData = async () => {
      // Check if user is authenticated before making API calls
      if (!authStore.isAuthenticated) {
        console.log('User not authenticated, skipping student data fetch')
        loading.value = false
        return
      }

      try {
        loading.value = true
        
        // Fetch dashboard stats
        const statsResponse = await api.get('/student/dashboard-stats/')
        stats.value = statsResponse.data || stats.value
        
        // Fetch current courses
        const coursesResponse = await api.get('/student/current-courses/')
        currentCourses.value = coursesResponse.data || []
        
        // Fetch upcoming events
        const eventsResponse = await api.get('/student/upcoming-events/')
        upcomingEvents.value = eventsResponse.data || []
        
        // Fetch recent grades
        const gradesResponse = await api.get('/student/recent-grades/')
        recentGrades.value = gradesResponse.data || []
        
        // Fetch application statistics
        const appStatsResponse = await api.get('/student/application-stats/')
        appStats.value = appStatsResponse.data || appStats.value
        
      } catch (error) {
        console.error('Failed to fetch student data:', error)
        // Don't show toast error as it might not be imported
        console.log('Failed to load student data')
      } finally {
        loading.value = false
      }
    }

    const getCourseStatusVariant = (status) => {
      const variants = {
        'Active': 'success',
        'Completed': 'primary',
        'Dropped': 'error',
        'Incomplete': 'warning'
      }
      return variants[status] || 'default'
    }

    const getGradeVariant = (grade) => {
      if (['A', 'A+'].includes(grade)) return 'success'
      if (['B', 'B+', 'A-'].includes(grade)) return 'primary'
      if (['C', 'C+', 'B-'].includes(grade)) return 'warning'
      return 'error'
    }

    const formatDate = (date) => {
      return new Date(date).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    onMounted(() => {
      // Only fetch data if user is authenticated
      if (authStore.isAuthenticated) {
        fetchStudentData()
      } else {
        loading.value = false
        console.log('User not authenticated, skipping dashboard data fetch')
      }
    })

    return {
      stats,
      appStats,
      currentCourses,
      upcomingEvents,
      recentGrades,
      loading,
      userFullName,
      activeAccount,
      studentId,
      currentSemester,
      academicYear,
      getCourseStatusVariant,
      getGradeVariant,
      formatDate,
      fetchStudentData
    }
  }
}
</script>
