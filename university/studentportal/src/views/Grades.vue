<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">My Grades & Transcript</h1>
        <p class="text-gray-600">View your academic performance and grades</p>
      </div>
      <div class="flex items-center space-x-3">
        <Select
          v-model="selectedTermId"
          :options="termOptions"
          placeholder="Select Term"
          size="sm"
        />
        <Button variant="outline" size="sm" @click="viewTranscript">
          <DocumentTextIcon class="h-4 w-4 mr-2" />
          View Transcript
        </Button>
        <Button variant="outline" size="sm" @click="exportGrades">
          <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
          Export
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
          <h4 class="text-sm font-medium text-red-800">Error Loading Grades</h4>
          <p class="text-sm text-red-700">{{ error.message }}</p>
        </div>
      </div>
    </div>

    <!-- Grade Stats -->
    <div v-else class="space-y-6">
      <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-primary-100 rounded-lg">
                <AcademicCapIcon class="h-6 w-6 text-primary-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Current GPA</p>
                <p class="text-2xl font-bold text-gray-900">{{ currentGPA }}</p>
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
                <p class="text-sm font-medium text-gray-600">Credits Earned</p>
                <p class="text-2xl font-bold text-gray-900">{{ totalCreditsEarned }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-info-100 rounded-lg">
                <ChartBarIcon class="h-6 w-6 text-info-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Courses Graded</p>
                <p class="text-2xl font-bold text-gray-900">{{ gradedCourses }}</p>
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
                <p class="text-sm font-medium text-gray-600">Pending Grades</p>
                <p class="text-2xl font-bold text-gray-900">{{ pendingGrades }}</p>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Grades List -->
      <Card v-if="grades.length > 0">
        <div class="p-6">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">
            {{ selectedTermId ? 'Term Grades' : 'All Grades' }}
          </h2>
          <div class="space-y-4">
            <div
              v-for="grade in grades"
              :key="grade.id"
              class="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200"
            >
              <div class="flex items-center justify-between">
                <div class="flex-1">
                  <div class="flex items-center space-x-3">
                    <div class="w-12 h-12 bg-indigo-100 rounded-lg flex items-center justify-center">
                      <span class="text-lg font-bold text-indigo-600">
                        {{ grade.grade || '?' }}
                      </span>
                    </div>
                    <div>
                      <h3 class="text-lg font-medium text-gray-900">
                        {{ grade.enrollment.section.course.code }} - {{ grade.enrollment.section.course.title }}
                      </h3>
                      <p class="text-sm text-gray-500">
                        Section {{ grade.enrollment.section.sectionNumber }} • 
                        {{ grade.enrollment.section.course.credits }} Credits • 
                        {{ grade.enrollment.section.term.name }}
                      </p>
                      <p v-if="grade.submittedBy" class="text-xs text-gray-400">
                        Submitted by {{ getInstructorName(grade.submittedBy) }} on {{ formatDate(grade.submittedAt) }}
                      </p>
                    </div>
                  </div>
                </div>

                <div class="ml-4 text-right space-y-2">
                  <div>
                    <p class="text-xs text-gray-500">Grade Points</p>
                    <p class="text-lg font-bold text-gray-900">{{ grade.gradePoints ? parseFloat(grade.gradePoints).toFixed(2) : 'N/A' }}</p>
                  </div>
                  <div>
                    <p class="text-xs text-gray-500">Credits Earned</p>
                    <p class="text-sm font-medium text-gray-900">{{ grade.earnedCredits || 0 }}</p>
                  </div>
                  <Badge :variant="getGradeStatusVariant(grade.status)">
                    {{ grade.status }}
                  </Badge>
                </div>
              </div>

              <div v-if="grade.comments" class="mt-3 p-3 bg-gray-50 rounded-lg">
                <p class="text-xs text-gray-500 mb-1">Instructor Comments:</p>
                <p class="text-sm text-gray-700">{{ grade.comments }}</p>
              </div>
            </div>
          </div>
        </div>
      </Card>

      <!-- Empty State -->
      <div v-else class="text-center py-12">
        <AcademicCapIcon class="h-16 w-16 text-gray-400 mx-auto mb-4" />
        <h3 class="text-lg font-medium text-gray-900 mb-2">No Grades Available</h3>
        <p class="text-gray-600">Grades will appear here once they are submitted by your instructors.</p>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { useQuery } from '@vue/apollo-composable'
import { useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'
import { GET_MY_GRADES, GET_ALL_TERMS } from '@/graphql/queries'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Select from '@/components/ui/Select.vue'
import Badge from '@/components/ui/Badge.vue'
import {
  AcademicCapIcon,
  CheckCircleIcon,
  ChartBarIcon,
  ClockIcon,
  ExclamationTriangleIcon,
  ArrowDownTrayIcon,
  DocumentTextIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'MyGrades',
  components: {
    Card,
    Button,
    Select,
    Badge,
    AcademicCapIcon,
    CheckCircleIcon,
    ChartBarIcon,
    ClockIcon,
    ExclamationTriangleIcon,
    ArrowDownTrayIcon,
    DocumentTextIcon
  },
  setup() {
    const router = useRouter()
    const toast = useToast()
    const selectedTermId = ref(null)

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

    // Fetch grades
    const { result, loading, error, refetch } = useQuery(
      GET_MY_GRADES,
      () => ({
        termId: selectedTermId.value
      }),
      {
        fetchPolicy: 'cache-and-network'
      }
    )

    const grades = computed(() => {
      return result.value?.myGrades || []
    })

    // Computed stats
    const currentGPA = computed(() => {
      if (grades.value.length === 0) return '0.00'

      const totalPoints = grades.value.reduce((sum, grade) => {
        const gradePoints = grade.gradePoints ? parseFloat(grade.gradePoints) : 0
        const credits = grade.enrollment?.section?.course?.credits || 0
        return sum + gradePoints * credits
      }, 0)

      const totalCredits = grades.value.reduce((sum, grade) => {
        return sum + (grade.enrollment?.section?.course?.credits || 0)
      }, 0)

      return totalCredits > 0 ? (totalPoints / totalCredits).toFixed(2) : '0.00'
    })

    const totalCreditsEarned = computed(() => {
      return grades.value.reduce((sum, grade) => {
        return sum + (grade.earnedCredits || 0)
      }, 0)
    })

    const gradedCourses = computed(() => {
      return grades.value.filter(g => g.grade && g.status === 'final').length
    })

    const pendingGrades = computed(() => {
      return grades.value.filter(g => !g.grade || g.status === 'pending').length
    })

    const getInstructorName = (user) => {
      if (!user) return 'Unknown'
      return `${user.firstName} ${user.lastName}`
    }

    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    const getGradeStatusVariant = (status) => {
      const variants = {
        'final': 'success',
        'pending': 'warning',
        'draft': 'info',
        'changed': 'warning'
      }
      return variants[status] || 'default'
    }

    const viewTranscript = () => {
      router.push('/transcript')
    }

    const exportGrades = () => {
      toast.info('Export functionality coming soon!')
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
      grades,
      currentGPA,
      totalCreditsEarned,
      gradedCourses,
      pendingGrades,
      getInstructorName,
      formatDate,
      getGradeStatusVariant,
      viewTranscript,
      exportGrades
    }
  }
}
</script>

