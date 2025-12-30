<template>
  <div class="h-full space-y-8">
    <!-- Welcome Section -->
    <div class="relative overflow-hidden rounded-3xl bg-gradient-to-br from-indigo-600 via-purple-600 to-indigo-700 p-8 md:p-12 text-white shadow-2xl">
      <!-- Dot pattern overlay -->
      <div class="absolute inset-0 dot-pattern opacity-20"></div>
      
      <!-- Content -->
      <div class="relative z-10">
        <div class="flex flex-col md:flex-row md:items-center md:justify-between">
          <div class="flex-1">
            <div class="flex items-center space-x-3 mb-4">
              <div class="w-10 h-10 bg-white/20 rounded-xl flex items-center justify-center backdrop-blur-sm">
                <svg class="h-5 w-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                </svg>
              </div>
              <div>
                <h1 class="text-2xl md:text-3xl font-bold mb-2 bg-gradient-to-r from-white to-white/80 bg-clip-text text-transparent">
                  Welcome back, {{ facultyName }}!
                </h1>
                <p class="text-white/90 text-base md:text-lg font-medium">
                  Here's an overview of your teaching assignments and student progress.
                </p>
              </div>
            </div>
            
            <!-- Enhanced status badges -->
            <div class="flex flex-wrap items-center gap-3 mt-6">
              <div class="flex items-center space-x-2 bg-white/20 backdrop-blur-sm px-4 py-2 rounded-full border border-white/30">
                <div class="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                <span class="text-sm font-medium">{{ facultyRank }}</span>
              </div>
              <div class="flex items-center space-x-2 bg-white/20 backdrop-blur-sm px-4 py-2 rounded-full border border-white/30">
                <div class="w-2 h-2 bg-blue-400 rounded-full animate-pulse"></div>
                <span class="text-sm font-medium">FACULTY PORTAL</span>
              </div>
              <div class="flex items-center space-x-2 bg-white/20 backdrop-blur-sm px-4 py-2 rounded-full border border-white/30">
                <div class="w-2 h-2 bg-yellow-400 rounded-full animate-pulse"></div>
                <span class="text-sm font-medium">{{ currentDate }}</span>
              </div>
            </div>
          </div>
          
          <!-- Quick stats preview -->
          <div class="mt-8 md:mt-0 md:ml-8">
            <div class="grid grid-cols-2 gap-4">
              <div class="bg-white/10 backdrop-blur-sm rounded-2xl p-4 border border-white/20">
                <div class="text-xl font-bold">{{ stats.courses }}</div>
                <div class="text-xs text-white/80">Active Courses</div>
              </div>
              <div class="bg-white/10 backdrop-blur-sm rounded-2xl p-4 border border-white/20">
                <div class="text-xl font-bold">{{ stats.students }}</div>
                <div class="text-xs text-white/80">Total Students</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      <div @click="navigateToTeachingAssignments" class="cursor-pointer">
        <StatsCard
          title="Active Courses"
          :value="stats.courses"
          :change="5.2"
          color="blue"
          :icon="AcademicCapIcon"
          trend="This semester"
        />
      </div>
      <div @click="navigateToCourseRoster" class="cursor-pointer">
        <StatsCard
          title="Total Students"
          :value="stats.students"
          :change="12.5"
          color="green"
          :icon="UserGroupIcon"
          trend="Across all courses"
        />
      </div>
      <div @click="navigateToGradeSubmission" class="cursor-pointer">
        <StatsCard
          title="Pending Grades"
          :value="stats.pendingGrades"
          :change="-8.1"
          color="yellow"
          :icon="ClipboardDocumentCheckIcon"
          trend="To be submitted"
        />
      </div>
      <div @click="navigateToAttendance" class="cursor-pointer">
        <StatsCard
          title="Attendance Rate"
          :value="`${stats.attendanceRate}%`"
          :change="3.2"
          color="purple"
          :icon="CalendarIcon"
          trend="Average this week"
        />
      </div>
    </div>

    <!-- Main Content Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Teaching Assignments -->
      <div class="lg:col-span-2">
        <Card>
          <div class="card-header">
            <div class="flex items-center justify-between">
              <h3 class="text-lg font-semibold text-gray-900">My Teaching Assignments</h3>
              <router-link
                to="/teaching-assignments"
                class="text-sm text-indigo-600 hover:text-indigo-500 font-medium flex items-center space-x-1"
              >
                <span>View all</span>
                <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                </svg>
              </router-link>
            </div>
          </div>
          <div class="card-body">
            <div v-if="loading" class="space-y-4">
              <div v-for="i in 3" :key="i" class="animate-pulse">
                <div class="flex items-center justify-between p-6 bg-gradient-to-r from-gray-50/50 to-gray-100/30 rounded-2xl border border-gray-200/50">
                  <div class="flex items-center space-x-4">
                    <div class="w-12 h-12 bg-gradient-to-br from-gray-200 to-gray-300 rounded-2xl animate-pulse"></div>
                    <div class="space-y-2">
                      <div class="h-4 bg-gray-200 rounded-lg w-40 animate-pulse"></div>
                      <div class="h-3 bg-gray-200 rounded-lg w-28 animate-pulse"></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div v-else-if="courses.length === 0" class="text-center py-12">
              <svg class="h-16 w-16 text-gray-400 mx-auto mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
              </svg>
              <p class="text-gray-500 text-lg">No teaching assignments yet</p>
              <p class="text-gray-400 text-sm mt-2">Your course assignments will appear here</p>
            </div>
            <div v-else class="space-y-4">
              <div
                v-for="course in courses.slice(0, 3)"
                :key="course.id"
                class="group flex items-center justify-between p-6 border border-gray-200 rounded-2xl hover:bg-gradient-to-r hover:from-indigo-50 hover:to-purple-50 hover:border-indigo-200 transition-all duration-200 cursor-pointer"
                @click="navigateToCourse(course.id)"
              >
                <div class="flex items-center space-x-4">
                  <div class="p-3 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-2xl group-hover:from-indigo-200 group-hover:to-purple-200 transition-colors">
                    <svg class="h-6 w-6 text-indigo-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                    </svg>
                  </div>
                  <div>
                    <h4 class="font-semibold text-gray-900 group-hover:text-indigo-700">{{ course.code }}</h4>
                    <p class="text-sm text-gray-500">{{ course.name }}</p>
                    <p class="text-xs text-gray-400 mt-1">{{ course.students }} students</p>
                  </div>
                </div>
                <div class="flex items-center space-x-2">
                  <span class="px-3 py-1 bg-green-100 text-green-700 text-xs font-medium rounded-full">Active</span>
                  <svg class="h-5 w-5 text-gray-400 group-hover:text-indigo-600 transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                  </svg>
                </div>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Quick Actions -->
      <div class="space-y-6">
        <Card>
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Quick Actions</h3>
          </div>
          <div class="card-body space-y-3">
            <button
              @click="navigateToGradeSubmission"
              class="w-full flex items-center space-x-3 p-4 bg-gradient-to-r from-blue-50 to-indigo-50 hover:from-blue-100 hover:to-indigo-100 rounded-xl transition-all duration-200 border border-blue-200/50"
            >
              <div class="p-2 bg-blue-100 rounded-lg">
                <svg class="h-5 w-5 text-blue-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div class="flex-1 text-left">
                <p class="font-medium text-gray-900">Submit Grades</p>
                <p class="text-xs text-gray-500">{{ stats.pendingGrades }} pending</p>
              </div>
            </button>

            <button
              @click="navigateToAttendance"
              class="w-full flex items-center space-x-3 p-4 bg-gradient-to-r from-green-50 to-emerald-50 hover:from-green-100 hover:to-emerald-100 rounded-xl transition-all duration-200 border border-green-200/50"
            >
              <div class="p-2 bg-green-100 rounded-lg">
                <svg class="h-5 w-5 text-green-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
              </div>
              <div class="flex-1 text-left">
                <p class="font-medium text-gray-900">Take Attendance</p>
                <p class="text-xs text-gray-500">Mark today's classes</p>
              </div>
            </button>

            <button
              @click="navigateToCourseMaterials"
              class="w-full flex items-center space-x-3 p-4 bg-gradient-to-r from-purple-50 to-pink-50 hover:from-purple-100 hover:to-pink-100 rounded-xl transition-all duration-200 border border-purple-200/50"
            >
              <div class="p-2 bg-purple-100 rounded-lg">
                <svg class="h-5 w-5 text-purple-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z" />
                </svg>
              </div>
              <div class="flex-1 text-left">
                <p class="font-medium text-gray-900">Upload Materials</p>
                <p class="text-xs text-gray-500">Share resources</p>
              </div>
            </button>
          </div>
        </Card>

        <!-- Recent Activity -->
        <Card>
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Recent Activity</h3>
          </div>
          <div class="card-body space-y-3">
            <div v-if="recentActivity.length === 0" class="text-center py-8">
              <svg class="h-12 w-12 text-gray-400 mx-auto mb-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <p class="text-gray-500 text-sm">No recent activity</p>
            </div>
            <div v-else class="space-y-3">
              <div
                v-for="activity in recentActivity.slice(0, 5)"
                :key="activity.id"
                class="flex items-start space-x-3 p-3 hover:bg-gray-50 rounded-lg transition-colors"
              >
                <div class="flex-shrink-0 w-2 h-2 bg-indigo-500 rounded-full mt-2"></div>
                <div class="flex-1 min-w-0">
                  <p class="text-sm text-gray-900">{{ activity.message }}</p>
                  <p class="text-xs text-gray-500 mt-1">{{ activity.time }}</p>
                </div>
              </div>
            </div>
          </div>
        </Card>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
  AcademicCapIcon,
  UserGroupIcon,
  ClipboardDocumentCheckIcon,
  CalendarIcon
} from '@heroicons/vue/24/outline'
import StatsCard from '@/components/ui/StatsCard.vue'
import Card from '@/components/ui/Card.vue'

export default {
  name: 'Dashboard',
  components: {
    StatsCard,
    Card
  },
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    const loading = ref(false)

    const facultyName = computed(() => {
      return authStore.user?.faculty_profile?.full_name || 'Faculty Member'
    })

    const facultyRank = computed(() => {
      return authStore.user?.faculty_profile?.current_rank || 'Lecturer'
    })

    const currentDate = computed(() => {
      return new Date().toLocaleDateString('en-US', {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    })

    // TODO: Replace with real data from GraphQL
    // For now, showing placeholder data until GraphQL queries are working
    const stats = ref({
      courses: 0,
      students: 0,
      pendingGrades: 0,
      attendanceRate: 0
    })

    const courses = ref([])

    const recentActivity = ref([])

    const navigateToTeachingAssignments = () => {
      router.push('/teaching-assignments')
    }

    const navigateToCourseRoster = () => {
      router.push('/course-roster')
    }

    const navigateToGradeSubmission = () => {
      router.push('/grade-submission')
    }

    const navigateToAttendance = () => {
      router.push('/attendance')
    }

    const navigateToCourseMaterials = () => {
      router.push('/course-materials')
    }

    const navigateToCourse = (courseId) => {
      router.push(`/teaching-assignments`)
    }

    return {
      loading,
      facultyName,
      facultyRank,
      currentDate,
      stats,
      courses,
      recentActivity,
      AcademicCapIcon,
      UserGroupIcon,
      ClipboardDocumentCheckIcon,
      CalendarIcon,
      navigateToTeachingAssignments,
      navigateToCourseRoster,
      navigateToGradeSubmission,
      navigateToAttendance,
      navigateToCourseMaterials,
      navigateToCourse
    }
  }
}
</script>

<style scoped>
.dot-pattern {
  background-image: radial-gradient(circle, rgba(255, 255, 255, 0.2) 1px, transparent 1px);
  background-size: 20px 20px;
}

.card-header {
  @apply p-6 border-b border-gray-200;
}

.card-body {
  @apply p-6;
}
</style>
