<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">My Enrollments</h1>
        <p class="text-gray-600">View and manage your enrolled courses</p>
      </div>
      <div class="flex items-center space-x-3">
        <Select
          v-model="selectedTermId"
          :options="termOptions"
          placeholder="Select Term"
          size="sm"
        />
        <Button variant="outline" size="sm" @click="refetchEnrollments">
          <ArrowPathIcon class="h-4 w-4 mr-2" />
          Refresh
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
          <h4 class="text-sm font-medium text-red-800">Error Loading Enrollments</h4>
          <p class="text-sm text-red-700">{{ error.message }}</p>
        </div>
      </div>
    </div>

    <!-- Enrollments List -->
    <div v-else-if="enrollments.length > 0" class="space-y-4">
      <Card
        v-for="enrollment in enrollments"
        :key="enrollment.id"
        class="hover:shadow-lg transition-shadow duration-200"
      >
        <div class="p-6">
          <div class="flex items-start justify-between">
            <!-- Course Info -->
            <div class="flex-1">
              <div class="flex items-center space-x-3">
                <div class="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center">
                  <AcademicCapIcon class="h-6 w-6 text-primary-600" />
                </div>
                <div>
                  <h3 class="text-lg font-semibold text-gray-900">
                    {{ enrollment.section.course.code }} - {{ enrollment.section.course.title }}
                  </h3>
                  <p class="text-sm text-gray-600">
                    Section {{ enrollment.section.sectionNumber }} • 
                    {{ enrollment.section.course.credits }} Credits • 
                    {{ enrollment.section.course.department.name }}
                  </p>
                  <p class="text-sm text-gray-500">
                    Instructor: {{ getInstructorName(enrollment.section.instructor) }}
                  </p>
                </div>
              </div>

              <!-- Enrollment Details -->
              <div class="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4">
                <div>
                  <p class="text-xs text-gray-500">Enrollment Date</p>
                  <p class="text-sm font-medium text-gray-900">{{ formatDate(enrollment.enrollmentDate) }}</p>
                </div>
                <div>
                  <p class="text-xs text-gray-500">Status</p>
                  <Badge :variant="getStatusVariant(enrollment.status)">
                    {{ enrollment.status }}
                  </Badge>
                </div>
                <div v-if="enrollment.grade">
                  <p class="text-xs text-gray-500">Grade</p>
                  <p class="text-sm font-medium text-gray-900">{{ enrollment.grade }}</p>
                </div>
                <div v-if="enrollment.gradePoints">
                  <p class="text-xs text-gray-500">Grade Points</p>
                  <p class="text-sm font-medium text-gray-900">{{ enrollment.gradePoints.toFixed(2) }}</p>
                </div>
              </div>
            </div>

            <!-- Actions -->
            <div class="ml-4 flex flex-col space-y-2">
              <Button
                v-if="enrollment.status === 'enrolled' && canDrop"
                variant="danger"
                size="sm"
                @click="handleDropCourse(enrollment.id)"
                :disabled="dropping"
              >
                <XMarkIcon class="h-4 w-4 mr-1" />
                Drop
              </Button>
              <Button
                variant="outline"
                size="sm"
                @click="viewCourseDetails(enrollment.section.course.id)"
              >
                <InformationCircleIcon class="h-4 w-4 mr-1" />
                Details
              </Button>
            </div>
          </div>
        </div>
      </Card>
    </div>

    <!-- Empty State -->
    <div v-else class="text-center py-12">
      <AcademicCapIcon class="h-16 w-16 text-gray-400 mx-auto mb-4" />
      <h3 class="text-lg font-medium text-gray-900 mb-2">No Enrollments Found</h3>
      <p class="text-gray-600 mb-6">You are not currently enrolled in any courses for this term.</p>
      <Button variant="primary" @click="$router.push('/courses')">
        Browse Course Catalog
      </Button>
    </div>

    <!-- Summary Stats -->
    <Card v-if="enrollments.length > 0">
      <div class="p-6">
        <h3 class="text-lg font-semibold text-gray-900 mb-4">Enrollment Summary</h3>
        <div class="grid grid-cols-2 md:grid-cols-4 gap-6">
          <div>
            <p class="text-sm text-gray-600">Total Courses</p>
            <p class="text-2xl font-bold text-gray-900">{{ enrollments.length }}</p>
          </div>
          <div>
            <p class="text-sm text-gray-600">Total Credits</p>
            <p class="text-2xl font-bold text-gray-900">{{ totalCredits }}</p>
          </div>
          <div>
            <p class="text-sm text-gray-600">Active Enrollments</p>
            <p class="text-2xl font-bold text-gray-900">{{ activeEnrollments }}</p>
          </div>
          <div>
            <p class="text-sm text-gray-600">Completed</p>
            <p class="text-2xl font-bold text-gray-900">{{ completedEnrollments }}</p>
          </div>
        </div>
      </div>
    </Card>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { useQuery, useMutation } from '@vue/apollo-composable'
import { useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'
import { GET_MY_ENROLLMENTS, GET_ALL_TERMS } from '@/graphql/queries'
import { DROP_SECTION } from '@/graphql/mutations'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Select from '@/components/ui/Select.vue'
import Badge from '@/components/ui/Badge.vue'
import {
  AcademicCapIcon,
  ArrowPathIcon,
  ExclamationTriangleIcon,
  XMarkIcon,
  InformationCircleIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'MyEnrollments',
  components: {
    Card,
    Button,
    Select,
    Badge,
    AcademicCapIcon,
    ArrowPathIcon,
    ExclamationTriangleIcon,
    XMarkIcon,
    InformationCircleIcon
  },
  setup() {
    const router = useRouter()
    const toast = useToast()
    const selectedTermId = ref(null)
    const dropping = ref(false)

    // Fetch all terms for dropdown
    const { result: termsResult } = useQuery(GET_ALL_TERMS)

    const termOptions = computed(() => {
      if (!termsResult.value?.allAcademicTerms) {
        return [{ value: null, label: 'All Terms' }]
      }
      return [
        { value: null, label: 'All Terms' },
        ...termsResult.value.allAcademicTerms.map(term => ({
          value: term.id,
          label: `${term.name} (${term.termType})`
        }))
      ]
    })

    // Fetch enrollments
    const { result, loading, error, refetch: refetchEnrollments } = useQuery(
      GET_MY_ENROLLMENTS,
      () => ({
        termId: selectedTermId.value,
        status: null
      }),
      {
        fetchPolicy: 'cache-and-network'
      }
    )

    const enrollments = computed(() => {
      return result.value?.myEnrollments || []
    })

    // Computed stats
    const totalCredits = computed(() => {
      return enrollments.value.reduce((sum, enrollment) => {
        return sum + (enrollment.section?.course?.credits || 0)
      }, 0)
    })

    const activeEnrollments = computed(() => {
      return enrollments.value.filter(e => e.status === 'enrolled').length
    })

    const completedEnrollments = computed(() => {
      return enrollments.value.filter(e => e.status === 'completed').length
    })

    const canDrop = computed(() => {
      // Add logic to check if drop period is active
      return true // For now, always allow
    })

    // Drop course mutation
    const { mutate: dropSection } = useMutation(DROP_SECTION)

    const handleDropCourse = async (enrollmentId) => {
      if (!confirm('Are you sure you want to drop this course? This action cannot be undone.')) {
        return
      }

      dropping.value = true
      try {
        const result = await dropSection({ enrollmentId })

        if (result.data?.dropSection?.success) {
          toast.success(result.data.dropSection.message || 'Course dropped successfully')
          await refetchEnrollments()
        } else {
          toast.error(result.data?.dropSection?.message || 'Failed to drop course')
        }
      } catch (err) {
        console.error('Error dropping course:', err)
        toast.error('An error occurred while dropping the course')
      } finally {
        dropping.value = false
      }
    }

    const viewCourseDetails = (courseId) => {
      router.push(`/courses/${courseId}`)
    }

    const getInstructorName = (instructor) => {
      if (!instructor?.user) return 'TBA'
      return `${instructor.user.firstName} ${instructor.user.lastName}`
    }

    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    const getStatusVariant = (status) => {
      const variants = {
        'enrolled': 'success',
        'completed': 'info',
        'dropped': 'warning',
        'withdrawn': 'danger',
        'pending': 'warning'
      }
      return variants[status] || 'default'
    }

    // Refetch when term changes
    watch(selectedTermId, () => {
      refetchEnrollments()
    })

    return {
      selectedTermId,
      termOptions,
      loading,
      error,
      enrollments,
      totalCredits,
      activeEnrollments,
      completedEnrollments,
      canDrop,
      dropping,
      refetchEnrollments,
      handleDropCourse,
      viewCourseDetails,
      getInstructorName,
      formatDate,
      getStatusVariant
    }
  }
}
</script>

