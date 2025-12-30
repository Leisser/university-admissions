<template>

    <div class="space-y-6">
      <!-- Header -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-gray-900">Course Catalog</h1>
          <p class="text-gray-600">Browse and search available courses</p>
        </div>
        <div class="flex items-center space-x-4">
          <Select
            v-model="selectedDepartment"
            :options="departments"
            placeholder="All Departments"
            class="w-48"
          />
          <Select
            v-model="selectedLevel"
            :options="levels"
            placeholder="All Levels"
            class="w-32"
          />
        </div>
      </div>

      <!-- Search and Filters -->
      <Card>
        <div class="card-body">
          <div class="flex flex-col md:flex-row gap-4">
            <div class="flex-1">
              <Input
                v-model="searchQuery"
                placeholder="Search courses by name, code, or description..."
                :icon="MagnifyingGlassIcon"
                @input="filterCourses"
              />
            </div>
            <div class="flex items-center space-x-4">
              <Button
                variant="outline"
                :icon="AdjustmentsHorizontalIcon"
                @click="showFilters = !showFilters"
              >
                Filters
              </Button>
              <Button
                variant="primary"
                :icon="BookmarkIcon"
                @click="viewEnrolledCourses"
              >
                My Courses
              </Button>
            </div>
          </div>

          <!-- Advanced Filters -->
          <div v-if="showFilters" class="mt-4 pt-4 border-t border-gray-200">
            <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
              <Select
                v-model="selectedCredits"
                :options="creditOptions"
                placeholder="Credits"
              />
              <Select
                v-model="selectedSemester"
                :options="semesterOptions"
                placeholder="Semester"
              />
              <Select
                v-model="selectedTime"
                :options="timeOptions"
                placeholder="Time"
              />
              <Select
                v-model="selectedInstructor"
                :options="instructorOptions"
                placeholder="Instructor"
              />
            </div>
          </div>
        </div>
      </Card>

      <!-- Loading State -->
      <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <Card v-for="i in 6" :key="i" class="animate-pulse">
          <div class="card-body">
            <div class="h-6 bg-gray-200 rounded w-1/3 mb-2"></div>
            <div class="h-4 bg-gray-200 rounded w-2/3 mb-4"></div>
            <div class="space-y-2 mb-4">
              <div class="h-3 bg-gray-200 rounded"></div>
              <div class="h-3 bg-gray-200 rounded"></div>
              <div class="h-3 bg-gray-200 rounded"></div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Course Grid -->
      <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <Card
          v-for="course in filteredCourses"
          :key="course.id"
          class="hover:shadow-lg transition-shadow duration-200 cursor-pointer"
          @click="viewCourseDetails(course)"
        >
          <div class="card-body">
            <div class="flex items-start justify-between mb-3">
              <div>
                <h3 class="text-lg font-semibold text-gray-900">{{ course.code }}</h3>
                <p class="text-sm text-gray-600">{{ course.name }}</p>
              </div>
              <Badge :variant="getCourseStatusVariant(course.status)">
                {{ course.status }}
              </Badge>
            </div>

            <div class="space-y-2 mb-4">
              <div class="flex items-center text-sm text-gray-600">
                <AcademicCapIcon class="h-4 w-4 mr-2" />
                {{ course.department }}
              </div>
              <div class="flex items-center text-sm text-gray-600">
                <UserIcon class="h-4 w-4 mr-2" />
                {{ course.instructor }}
              </div>
              <div class="flex items-center text-sm text-gray-600">
                <ClockIcon class="h-4 w-4 mr-2" />
                {{ course.credits }} credits
              </div>
              <div class="flex items-center text-sm text-gray-600">
                <CalendarIcon class="h-4 w-4 mr-2" />
                {{ course.semester }}
              </div>
            </div>

            <p class="text-sm text-gray-700 mb-4 line-clamp-3">{{ course.description }}</p>

            <div class="flex items-center justify-between">
              <div class="flex items-center space-x-2">
                <span class="text-sm font-medium text-gray-900">{{ course.enrolled }}/{{ course.capacity }}</span>
                <span class="text-sm text-gray-600">students</span>
              </div>
              <div class="flex items-center space-x-2">
                <Button
                  v-if="course.status === 'available'"
                  variant="primary"
                  size="sm"
                  @click.stop="enrollInCourse(course)"
                >
                  Enroll
                </Button>
                <Button
                  v-else-if="course.status === 'enrolled'"
                  variant="outline"
                  size="sm"
                  @click.stop="unenrollFromCourse(course)"
                >
                  Unenroll
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  :icon="EyeIcon"
                  @click.stop="viewCourseDetails(course)"
                >
                  View
                </Button>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Pagination -->
      <div class="flex items-center justify-between">
        <p class="text-sm text-gray-700">
          Showing {{ filteredCourses.length }} of {{ courses.length }} courses
        </p>
        <div class="flex items-center space-x-2">
          <Button
            variant="outline"
            size="sm"
            :disabled="currentPage === 1"
            @click="currentPage--"
          >
            Previous
          </Button>
          <span class="text-sm text-gray-700">
            Page {{ currentPage }} of {{ totalPages }}
          </span>
          <Button
            variant="outline"
            size="sm"
            :disabled="currentPage === totalPages"
            @click="currentPage++"
          >
            Next
          </Button>
        </div>
      </div>
    </div>

    <!-- Course Details Modal -->
    <Modal
      v-if="selectedCourse"
      :is-open="showCourseModal"
      @close="closeCourseModal"
      size="lg"
    >
      <div class="p-6">
        <div class="flex items-start justify-between mb-6">
          <div>
            <h2 class="text-2xl font-bold text-gray-900">{{ selectedCourse.code }}</h2>
            <p class="text-lg text-gray-600">{{ selectedCourse.name }}</p>
          </div>
          <Badge :variant="getCourseStatusVariant(selectedCourse.status)">
            {{ selectedCourse.status }}
          </Badge>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
          <div>
            <h3 class="text-lg font-semibold text-gray-900 mb-3">Course Information</h3>
            <div class="space-y-2">
              <div class="flex justify-between">
                <span class="text-gray-600">Department:</span>
                <span class="font-medium">{{ selectedCourse.department }}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-gray-600">Credits:</span>
                <span class="font-medium">{{ selectedCourse.credits }}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-gray-600">Semester:</span>
                <span class="font-medium">{{ selectedCourse.semester }}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-gray-600">Instructor:</span>
                <span class="font-medium">{{ selectedCourse.instructor }}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-gray-600">Schedule:</span>
                <span class="font-medium">{{ selectedCourse.schedule }}</span>
              </div>
            </div>
          </div>

          <div>
            <h3 class="text-lg font-semibold text-gray-900 mb-3">Enrollment</h3>
            <div class="space-y-2">
              <div class="flex justify-between">
                <span class="text-gray-600">Enrolled:</span>
                <span class="font-medium">{{ selectedCourse.enrolled }}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-gray-600">Capacity:</span>
                <span class="font-medium">{{ selectedCourse.capacity }}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-gray-600">Available:</span>
                <span class="font-medium">{{ selectedCourse.capacity - selectedCourse.enrolled }}</span>
              </div>
            </div>
            <ProgressBar
              :value="selectedCourse.enrolled"
              :max="selectedCourse.capacity"
              variant="primary"
              class="mt-3"
            />
          </div>
        </div>

        <div class="mb-6">
          <h3 class="text-lg font-semibold text-gray-900 mb-3">Description</h3>
          <p class="text-gray-700">{{ selectedCourse.description }}</p>
        </div>

        <div class="mb-6">
          <h3 class="text-lg font-semibold text-gray-900 mb-3">Prerequisites</h3>
          <div v-if="selectedCourse.prerequisites.length > 0" class="flex flex-wrap gap-2">
            <Badge
              v-for="prereq in selectedCourse.prerequisites"
              :key="prereq"
              variant="outline"
            >
              {{ prereq }}
            </Badge>
          </div>
          <p v-else class="text-gray-600">No prerequisites required</p>
        </div>

        <div class="flex items-center justify-end space-x-3">
          <Button variant="outline" @click="closeCourseModal">
            Close
          </Button>
          <Button
            v-if="selectedCourse.status === 'available'"
            variant="primary"
            @click="enrollInCourse(selectedCourse)"
          >
            Enroll in Course
          </Button>
          <Button
            v-else-if="selectedCourse.status === 'enrolled'"
            variant="error"
            @click="unenrollFromCourse(selectedCourse)"
          >
            Unenroll
          </Button>
        </div>
      </div>
    </Modal>

</template>

<script>
import { ref, computed, onMounted, watch } from 'vue'
import { useToast } from 'vue-toastification'
import { useQuery } from '@vue/apollo-composable'
import {
  MagnifyingGlassIcon,
  AdjustmentsHorizontalIcon,
  BookmarkIcon,
  AcademicCapIcon,
  UserIcon,
  ClockIcon,
  CalendarIcon,
  EyeIcon
} from '@heroicons/vue/24/outline'

import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Badge from '@/components/ui/Badge.vue'
import Modal from '@/components/ui/Modal.vue'
import ProgressBar from '@/components/ui/ProgressBar.vue'
import { GET_ALL_COURSES, GET_ALL_DEPARTMENTS } from '@/graphql/queries'

export default {
  name: 'CourseCatalog',
  components: {
    MagnifyingGlassIcon,
    AdjustmentsHorizontalIcon,
    BookmarkIcon,
    AcademicCapIcon,
    UserIcon,
    ClockIcon,
    CalendarIcon,
    EyeIcon,
    Card,
    Button,
    Input,
    Select,
    Badge,
    Modal,
    ProgressBar
  },
  setup() {
    const toast = useToast()

    // GraphQL Queries
    const { result: coursesResult, loading: coursesLoading, error: coursesError, refetch: refetchCourses } = useQuery(GET_ALL_COURSES)
    const { result: deptsResult, loading: deptsLoading } = useQuery(GET_ALL_DEPARTMENTS)

    // State
    const searchQuery = ref('')
    const selectedDepartment = ref('')
    const selectedLevel = ref('')
    const selectedCredits = ref('')
    const selectedSemester = ref('')
    const selectedTime = ref('')
    const selectedInstructor = ref('')
    const showFilters = ref(false)
    const currentPage = ref(1)
    const selectedCourse = ref(null)
    const showCourseModal = ref(false)

    // Get courses from GraphQL
    const courses = computed(() => {
      if (!coursesResult.value?.allCourses) return []
      return coursesResult.value.allCourses.map(course => ({
        id: course.id,
        code: course.code,
        name: course.title,
        department: course.department?.name || 'N/A',
        departmentId: course.department?.id,
        instructor: 'TBA', // Will be populated when we add instructor data
        credits: course.credits,
        semester: 'Current', // Will be populated from academic term
        description: course.description || 'No description available',
        enrolled: 0, // Will be populated from enrollment data
        capacity: 30, // Default capacity
        status: 'available',
        schedule: 'TBA',
        prerequisites: [],
        level: course.level
      }))
    })

    // Loading state
    const loading = computed(() => coursesLoading.value || deptsLoading.value)

    // Error handling
    watch(coursesError, (error) => {
      if (error) {
        toast.error('Failed to load courses. Please try again.')
        console.error('GraphQL Error:', error)
      }
    })

    // Filter options from GraphQL data
    const departments = computed(() => {
      if (!deptsResult.value?.allDepartments) {
        return [{ value: '', label: 'All Departments' }]
      }
      return [
        { value: '', label: 'All Departments' },
        ...deptsResult.value.allDepartments.map(dept => ({
          value: dept.id,
          label: dept.name
        }))
      ]
    })

    const levels = ref([
      { value: '', label: 'All Levels' },
      { value: '100', label: '100 Level' },
      { value: '200', label: '200 Level' },
      { value: '300', label: '300 Level' },
      { value: '400', label: '400 Level' }
    ])

    const creditOptions = ref([
      { value: '', label: 'All Credits' },
      { value: '1', label: '1 Credit' },
      { value: '2', label: '2 Credits' },
      { value: '3', label: '3 Credits' },
      { value: '4', label: '4 Credits' }
    ])

    const semesterOptions = ref([
      { value: '', label: 'All Semesters' },
      { value: 'Fall 2024', label: 'Fall 2024' },
      { value: 'Spring 2025', label: 'Spring 2025' },
      { value: 'Summer 2025', label: 'Summer 2025' }
    ])

    const timeOptions = ref([
      { value: '', label: 'All Times' },
      { value: 'morning', label: 'Morning (8:00-12:00)' },
      { value: 'afternoon', label: 'Afternoon (12:00-17:00)' },
      { value: 'evening', label: 'Evening (17:00-21:00)' }
    ])

    const instructorOptions = ref([
      { value: '', label: 'All Instructors' },
      { value: 'Dr. Sarah Johnson', label: 'Dr. Sarah Johnson' },
      { value: 'Prof. Michael Chen', label: 'Prof. Michael Chen' },
      { value: 'Dr. Emily Rodriguez', label: 'Dr. Emily Rodriguez' }
    ])

    // Computed
    const filteredCourses = computed(() => {
      let filtered = courses.value

      if (searchQuery.value) {
        const query = searchQuery.value.toLowerCase()
        filtered = filtered.filter(course =>
          course.name.toLowerCase().includes(query) ||
          course.code.toLowerCase().includes(query) ||
          course.description.toLowerCase().includes(query)
        )
      }

      if (selectedDepartment.value) {
        filtered = filtered.filter(course => course.departmentId === selectedDepartment.value)
      }

      if (selectedLevel.value) {
        filtered = filtered.filter(course => course.level.toString() === selectedLevel.value)
      }

      if (selectedCredits.value) {
        filtered = filtered.filter(course => course.credits.toString() === selectedCredits.value)
      }

      if (selectedSemester.value) {
        filtered = filtered.filter(course => course.semester === selectedSemester.value)
      }

      return filtered
    })

    const totalPages = computed(() => {
      return Math.ceil(filteredCourses.value.length / 6) // 6 courses per page
    })

    // Methods
    const filterCourses = () => {
      // Filtering is handled by computed property
    }

    const getCourseStatusVariant = (status) => {
      const variants = {
        'available': 'success',
        'enrolled': 'primary',
        'full': 'warning',
        'closed': 'error'
      }
      return variants[status] || 'default'
    }

    const viewCourseDetails = (course) => {
      selectedCourse.value = course
      showCourseModal.value = true
    }

    const closeCourseModal = () => {
      showCourseModal.value = false
      selectedCourse.value = null
    }

    const enrollInCourse = (course) => {
      course.status = 'enrolled'
      course.enrolled++
      toast.success(`Successfully enrolled in ${course.code}`)
      closeCourseModal()
    }

    const unenrollFromCourse = (course) => {
      course.status = 'available'
      course.enrolled--
      toast.success(`Successfully unenrolled from ${course.code}`)
      closeCourseModal()
    }

    const viewEnrolledCourses = () => {
      // Filter to show only enrolled courses
      selectedDepartment.value = ''
      selectedLevel.value = ''
      searchQuery.value = ''
      // In a real app, this would navigate to a dedicated enrolled courses view
      toast.info('Showing enrolled courses')
    }

    onMounted(() => {
      console.log('Loading course catalog from GraphQL...')
    })

    return {
      searchQuery,
      selectedDepartment,
      selectedLevel,
      selectedCredits,
      selectedSemester,
      selectedTime,
      selectedInstructor,
      showFilters,
      currentPage,
      selectedCourse,
      showCourseModal,
      courses,
      departments,
      levels,
      creditOptions,
      semesterOptions,
      timeOptions,
      instructorOptions,
      filteredCourses,
      totalPages,
      filterCourses,
      getCourseStatusVariant,
      viewCourseDetails,
      closeCourseModal,
      enrollInCourse,
      unenrollFromCourse,
      viewEnrolledCourses,
      loading,
      refetchCourses
    }
  }
}
</script>
