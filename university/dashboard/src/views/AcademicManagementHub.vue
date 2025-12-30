<template>
  <div class="min-h-screen bg-gray-50/30 p-6">
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-bold text-gray-900 mb-2">Academic Management Hub</h1>
      <p class="text-gray-600">Central dashboard for managing academic operations</p>
    </div>

    <!-- Quick Stats -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <Card>
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-600 mb-1">Current Term</p>
            <p class="text-2xl font-bold text-gray-900">{{ currentTerm?.name || 'N/A' }}</p>
          </div>
          <CalendarIcon class="h-12 w-12 text-blue-500" />
        </div>
      </Card>

      <Card>
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-600 mb-1">Active Courses</p>
            <p class="text-2xl font-bold text-gray-900">{{ stats.activeCourses || 0 }}</p>
          </div>
          <BookOpenIcon class="h-12 w-12 text-green-500" />
        </div>
      </Card>

      <Card>
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-600 mb-1">Total Sections</p>
            <p class="text-2xl font-bold text-gray-900">{{ stats.totalSections || 0 }}</p>
          </div>
          <RectangleGroupIcon class="h-12 w-12 text-purple-500" />
        </div>
      </Card>

      <Card>
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-600 mb-1">Total Enrollments</p>
            <p class="text-2xl font-bold text-gray-900">{{ stats.totalEnrollments || 0 }}</p>
          </div>
          <UserGroupIcon class="h-12 w-12 text-orange-500" />
        </div>
      </Card>
    </div>

    <!-- Quick Actions -->
    <Card class="mb-8">
      <h2 class="text-xl font-semibold text-gray-900 mb-4">Quick Actions</h2>
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <ButtonComponent
          @click="$router.push('/dashboard/courses')"
          variant="primary"
          class="w-full justify-center"
        >
          <PlusIcon class="h-5 w-5 mr-2" />
          Create Course
        </ButtonComponent>

        <ButtonComponent
          @click="$router.push('/dashboard/course-sections')"
          variant="primary"
          class="w-full justify-center"
        >
          <PlusIcon class="h-5 w-5 mr-2" />
          Create Section
        </ButtonComponent>

        <ButtonComponent
          @click="$router.push('/dashboard/academic-terms')"
          variant="secondary"
          class="w-full justify-center"
        >
          <CalendarIcon class="h-5 w-5 mr-2" />
          Manage Terms
        </ButtonComponent>

        <ButtonComponent
          @click="$router.push('/dashboard/enrollments')"
          variant="secondary"
          class="w-full justify-center"
        >
          <UserPlusIcon class="h-5 w-5 mr-2" />
          Manage Enrollments
        </ButtonComponent>
      </div>
    </Card>

    <!-- Main Content Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
      <!-- Academic Calendar -->
      <Card>
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-xl font-semibold text-gray-900">Academic Calendar</h2>
          <ButtonComponent
            @click="$router.push('/dashboard/academic-terms')"
            variant="ghost"
            size="sm"
          >
            View All
          </ButtonComponent>
        </div>
        <div v-if="currentTerm" class="space-y-4">
          <div class="border-l-4 border-blue-500 pl-4">
            <p class="font-semibold text-gray-900">{{ currentTerm.name || currentTerm.term_code || 'Current Term' }}</p>
            <p class="text-sm text-gray-600">
              <span v-if="currentTerm.start_date">{{ formatDate(currentTerm.start_date) }}</span>
              <span v-if="currentTerm.start_date && currentTerm.end_date"> - </span>
              <span v-if="currentTerm.end_date">{{ formatDate(currentTerm.end_date) }}</span>
              <span v-if="!currentTerm.start_date && !currentTerm.end_date">Dates not available</span>
            </p>
          </div>
          <div v-if="upcomingTerms.length > 0" class="space-y-2">
            <p class="text-sm font-medium text-gray-700">Upcoming Terms:</p>
            <div
              v-for="term in upcomingTerms.slice(0, 3)"
              :key="term.id"
              class="text-sm text-gray-600 pl-4"
            >
              {{ term.name || term.term_code || 'Term' }}<span v-if="term.start_date"> - {{ formatDate(term.start_date) }}</span>
            </div>
          </div>
        </div>
        <div v-else class="text-center py-8 text-gray-500">
          <CalendarIcon class="h-12 w-12 mx-auto mb-2 opacity-50" />
          <p>No current term found</p>
        </div>
      </Card>

      <!-- Recent Activities -->
      <Card>
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-xl font-semibold text-gray-900">Recent Activities</h2>
          <ButtonComponent variant="ghost" size="sm">
            View All
          </ButtonComponent>
        </div>
        <div v-if="recentActivities.length > 0" class="space-y-3">
          <div
            v-for="activity in recentActivities"
            :key="activity.id"
            class="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg"
          >
            <div
              :class="[
                'flex-shrink-0 w-2 h-2 rounded-full mt-2',
                activity.type === 'enrollment' ? 'bg-green-500' :
                activity.type === 'section' ? 'bg-blue-500' :
                'bg-gray-500'
              ]"
            ></div>
            <div class="flex-1 min-w-0">
              <p class="text-sm font-medium text-gray-900">{{ activity.title }}</p>
              <p class="text-xs text-gray-500">{{ formatDateTime(activity.created_at) }}</p>
            </div>
          </div>
        </div>
        <div v-else class="text-center py-8 text-gray-500">
          <p>No recent activities</p>
        </div>
      </Card>
    </div>

    <!-- Management Sections -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <!-- Course Management -->
      <Card class="hover:shadow-lg transition-shadow cursor-pointer"
            @click="$router.push('/dashboard/courses')">
        <div class="flex items-center space-x-4 mb-4">
          <div class="p-3 bg-blue-100 rounded-lg">
            <BookOpenIcon class="h-6 w-6 text-blue-600" />
          </div>
          <div>
            <h3 class="text-lg font-semibold text-gray-900">Courses</h3>
            <p class="text-sm text-gray-600">{{ stats.activeCourses || 0 }} active</p>
          </div>
        </div>
        <p class="text-sm text-gray-600 mb-4">
          Manage course catalog, prerequisites, and course details
        </p>
        <ButtonComponent variant="ghost" size="sm" class="w-full">
          Manage Courses →
        </ButtonComponent>
      </Card>

      <!-- Section Management -->
      <Card class="hover:shadow-lg transition-shadow cursor-pointer"
            @click="$router.push('/dashboard/course-sections')">
        <div class="flex items-center space-x-4 mb-4">
          <div class="p-3 bg-purple-100 rounded-lg">
            <RectangleGroupIcon class="h-6 w-6 text-purple-600" />
          </div>
          <div>
            <h3 class="text-lg font-semibold text-gray-900">Course Sections</h3>
            <p class="text-sm text-gray-600">{{ stats.totalSections || 0 }} sections</p>
          </div>
        </div>
        <p class="text-sm text-gray-600 mb-4">
          Create and manage course sections, scheduling, and capacity
        </p>
        <ButtonComponent variant="ghost" size="sm" class="w-full">
          Manage Sections →
        </ButtonComponent>
      </Card>

      <!-- Enrollment Management -->
      <Card class="hover:shadow-lg transition-shadow cursor-pointer"
            @click="$router.push('/dashboard/enrollments')">
        <div class="flex items-center space-x-4 mb-4">
          <div class="p-3 bg-green-100 rounded-lg">
            <UserPlusIcon class="h-6 w-6 text-green-600" />
          </div>
          <div>
            <h3 class="text-lg font-semibold text-gray-900">Enrollments</h3>
            <p class="text-sm text-gray-600">{{ stats.totalEnrollments || 0 }} enrollments</p>
          </div>
        </div>
        <p class="text-sm text-gray-600 mb-4">
          View and manage student enrollments, waitlists, and capacity
        </p>
        <ButtonComponent variant="ghost" size="sm" class="w-full">
          Manage Enrollments →
        </ButtonComponent>
      </Card>

      <!-- Faculty Management -->
      <Card class="hover:shadow-lg transition-shadow cursor-pointer"
            @click="$router.push('/dashboard/faculty')">
        <div class="flex items-center space-x-4 mb-4">
          <div class="p-3 bg-orange-100 rounded-lg">
            <UserGroupIcon class="h-6 w-6 text-orange-600" />
          </div>
          <div>
            <h3 class="text-lg font-semibold text-gray-900">Faculty</h3>
            <p class="text-sm text-gray-600">{{ stats.totalFaculty || 0 }} faculty</p>
          </div>
        </div>
        <p class="text-sm text-gray-600 mb-4">
          Manage faculty profiles, appointments, and assignments
        </p>
        <ButtonComponent variant="ghost" size="sm" class="w-full">
          Manage Faculty →
        </ButtonComponent>
      </Card>

      <!-- Academic Terms -->
      <Card class="hover:shadow-lg transition-shadow cursor-pointer"
            @click="$router.push('/dashboard/academic-terms')">
        <div class="flex items-center space-x-4 mb-4">
          <div class="p-3 bg-indigo-100 rounded-lg">
            <CalendarIcon class="h-6 w-6 text-indigo-600" />
          </div>
          <div>
            <h3 class="text-lg font-semibold text-gray-900">Academic Terms</h3>
            <p class="text-sm text-gray-600">Calendar management</p>
          </div>
        </div>
        <p class="text-sm text-gray-600 mb-4">
          Create and manage academic terms, years, and important dates
        </p>
        <ButtonComponent variant="ghost" size="sm" class="w-full">
          Manage Terms →
        </ButtonComponent>
      </Card>

      <!-- Grades -->
      <Card class="hover:shadow-lg transition-shadow cursor-pointer"
            @click="$router.push('/dashboard/grades')">
        <div class="flex items-center space-x-4 mb-4">
          <div class="p-3 bg-yellow-100 rounded-lg">
            <ChartBarIcon class="h-6 w-6 text-yellow-600" />
          </div>
          <div>
            <h3 class="text-lg font-semibold text-gray-900">Grades</h3>
            <p class="text-sm text-gray-600">Grade management</p>
          </div>
        </div>
        <p class="text-sm text-gray-600 mb-4">
          View and manage grade submissions, scales, and academic standing
        </p>
        <ButtonComponent variant="ghost" size="sm" class="w-full">
          Manage Grades →
        </ButtonComponent>
      </Card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import Card from '@/components/ui/Card.vue'
import ButtonComponent from '@/components/ui/Button.vue'
import {
  CalendarIcon,
  BookOpenIcon,
  RectangleGroupIcon,
  UserGroupIcon,
  UserPlusIcon,
  PlusIcon,
  ChartBarIcon,
  AcademicCapIcon
} from '@heroicons/vue/24/outline'
import api from '@/services/api'

const router = useRouter()

const currentTerm = ref(null)
const upcomingTerms = ref([])
const stats = ref({
  activeCourses: 0,
  totalSections: 0,
  totalEnrollments: 0,
  totalFaculty: 0
})
const recentActivities = ref([])
const loading = ref(false)

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' })
}

const formatDateTime = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('en-US', { 
    year: 'numeric', 
    month: 'short', 
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// Helper function to get count from paginated or non-paginated response
const getCountFromResponse = (data) => {
  if (data?.count !== undefined) {
    // Paginated response
    return data.count
  } else if (Array.isArray(data)) {
    // Array response
    return data.length
  } else if (data?.results) {
    // Paginated response with results array
    return data.count || data.results.length
  }
  return 0
}

// Helper function to get data array from paginated or non-paginated response
const getDataFromResponse = (data) => {
  if (Array.isArray(data)) {
    return data
  } else if (data?.results) {
    return data.results
  }
  return []
}

const loadData = async () => {
  loading.value = true
  try {
    // Use consolidated dashboard stats endpoint
    const response = await api.get('/api/academics/v1/dashboard/stats/')
    const data = response.data
    
    // Update statistics
    if (data.stats) {
      stats.value.activeCourses = data.stats.active_courses || 0
      stats.value.totalSections = data.stats.total_sections || 0
      stats.value.totalEnrollments = data.stats.total_enrollments || 0
      stats.value.totalFaculty = data.stats.total_faculty || 0
    }
    
    // Update current term
    if (data.current_term) {
      currentTerm.value = {
        id: data.current_term.id,
        name: data.current_term.name,
        term_code: data.current_term.term_code,
        start_date: data.current_term.start_date,
        end_date: data.current_term.end_date,
        academic_year: data.current_term.academic_year
      }
    } else {
      currentTerm.value = null
    }
    
    // Update upcoming terms
    if (data.upcoming_terms && Array.isArray(data.upcoming_terms)) {
      upcomingTerms.value = data.upcoming_terms.map(term => ({
        id: term.id,
        name: term.name,
        term_code: term.term_code,
        start_date: term.start_date,
        end_date: term.end_date,
        academic_year: term.academic_year
      }))
    } else {
      upcomingTerms.value = []
    }
    
    // Update recent activities
    if (data.recent_activities && Array.isArray(data.recent_activities)) {
      recentActivities.value = data.recent_activities
    } else {
      recentActivities.value = []
    }
    
  } catch (error) {
    console.error('Error loading academic dashboard data:', error)
    // Set defaults on error
    stats.value = {
      activeCourses: 0,
      totalSections: 0,
      totalEnrollments: 0,
      totalFaculty: 0
    }
    currentTerm.value = null
    upcomingTerms.value = []
    recentActivities.value = []
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

