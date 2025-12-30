<template>

    <div class="space-y-6">
      <!-- Header -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-gray-900">Academic Records</h1>
          <p class="text-gray-600">View your academic performance and records</p>
        </div>
        <Button variant="primary" :icon="DocumentArrowDownIcon" @click="downloadTranscript">
          Download Transcript
        </Button>
      </div>

      <!-- Academic Summary -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card>
          <div class="text-center">
            <div class="text-3xl font-bold text-primary-600 mb-2">{{ academicSummary.gpa }}</div>
            <div class="text-sm text-gray-600">Current GPA</div>
          </div>
        </Card>
        <Card>
          <div class="text-center">
            <div class="text-3xl font-bold text-success-600 mb-2">{{ academicSummary.creditsCompleted }}</div>
            <div class="text-sm text-gray-600">Credits Completed</div>
          </div>
        </Card>
        <Card>
          <div class="text-center">
            <div class="text-3xl font-bold text-warning-600 mb-2">{{ academicSummary.creditsRemaining }}</div>
            <div class="text-sm text-gray-600">Credits Remaining</div>
          </div>
        </Card>
      </div>

      <!-- Academic Years -->
      <div class="space-y-6">
        <div v-for="year in academicYears" :key="year.year" class="space-y-4">
          <div class="flex items-center justify-between">
            <h2 class="text-xl font-semibold text-gray-900">{{ year.year }} Academic Year</h2>
            <Badge :variant="year.status === 'completed' ? 'success' : year.status === 'current' ? 'primary' : 'default'">
              {{ year.status }}
            </Badge>
          </div>
          
          <Card>
            <div class="card-body">
              <div class="space-y-4">
                <div v-for="semester in year.semesters" :key="semester.name" class="border-b border-gray-200 pb-4 last:border-b-0">
                  <div class="flex items-center justify-between mb-3">
                    <h3 class="text-lg font-medium text-gray-900">{{ semester.name }}</h3>
                    <div class="flex items-center space-x-4">
                      <span class="text-sm text-gray-600">GPA: {{ semester.gpa }}</span>
                      <span class="text-sm text-gray-600">{{ semester.credits }} credits</span>
                    </div>
                  </div>
                  
                  <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    <div
                      v-for="course in semester.courses"
                      :key="course.code"
                      class="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
                    >
                      <div class="flex items-center justify-between mb-2">
                        <h4 class="font-medium text-gray-900">{{ course.code }}</h4>
                        <Badge :variant="getGradeVariant(course.grade)">
                          {{ course.grade }}
                        </Badge>
                      </div>
                      <p class="text-sm text-gray-600 mb-2">{{ course.name }}</p>
                      <div class="flex items-center justify-between text-sm text-gray-500">
                        <span>{{ course.credits }} credits</span>
                        <span>{{ course.points }} points</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </Card>
        </div>
      </div>

      <!-- Grade Distribution Chart -->
      <Card>
        <div class="card-header">
          <h3 class="text-lg font-semibold text-gray-900">Grade Distribution</h3>
        </div>
        <div class="card-body">
          <div class="grid grid-cols-2 md:grid-cols-5 gap-4">
            <div v-for="grade in gradeDistribution" :key="grade.letter" class="text-center">
              <div class="text-2xl font-bold mb-1" :class="getGradeColor(grade.letter)">
                {{ grade.letter }}
              </div>
              <div class="text-sm text-gray-600">{{ grade.count }} courses</div>
              <div class="w-full bg-gray-200 rounded-full h-2 mt-2">
                <div
                  class="h-2 rounded-full"
                  :class="getGradeColor(grade.letter)"
                  :style="{ width: `${(grade.count / totalCourses) * 100}%` }"
                ></div>
              </div>
            </div>
          </div>
        </div>
      </Card>
    </div>

</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useToast } from 'vue-toastification'
import { useQuery } from '@vue/apollo-composable'
import { GET_MY_TRANSCRIPT, GET_MY_DEGREE_PROGRESS } from '@/graphql/queries'
import {
  DocumentArrowDownIcon,
  AcademicCapIcon,
  BookOpenIcon
} from '@heroicons/vue/24/outline'

import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Badge from '@/components/ui/Badge.vue'

export default {
  name: 'AcademicRecords',
  components: {
    DocumentArrowDownIcon,
    AcademicCapIcon,
    BookOpenIcon,
    Card,
    Button,
    Badge
  },
  setup() {
    const toast = useToast()

    // Fetch transcript
    const { result: transcriptResult, loading: transcriptLoading } = useQuery(GET_MY_TRANSCRIPT, null, {
      fetchPolicy: 'cache-and-network'
    })

    // Fetch degree progress
    const { result: progressResult, loading: progressLoading } = useQuery(GET_MY_DEGREE_PROGRESS, null, {
      fetchPolicy: 'cache-and-network'
    })

    const transcript = computed(() => transcriptResult.value?.myTranscript || [])
    const degreeProgress = computed(() => progressResult.value?.myDegreeProgress)

    const loading = computed(() => transcriptLoading.value || progressLoading.value)

    const academicSummary = computed(() => {
      if (!degreeProgress.value) {
        return {
          gpa: '0.00',
          creditsCompleted: 0,
          creditsRemaining: 0
        }
      }
      return {
        gpa: degreeProgress.value.cumulativeGpa?.toFixed(2) || '0.00',
        creditsCompleted: degreeProgress.value.totalCreditsEarned || 0,
        creditsRemaining: degreeProgress.value.totalCreditsRemaining || 0
      }
    })

    // Group transcript by academic year and term
    const academicYears = computed(() => {
      if (!transcript.value.length) return []

      const yearMap = new Map()

      transcript.value.forEach(grade => {
        const term = grade.enrollment.section.term
        const academicYear = term.academicYear
        const yearKey = academicYear.name

        if (!yearMap.has(yearKey)) {
          yearMap.set(yearKey, {
            year: yearKey,
            status: academicYear.startYear === new Date().getFullYear() ? 'current' : 'completed',
            semesters: new Map()
          })
        }

        const year = yearMap.get(yearKey)
        const termKey = term.name

        if (!year.semesters.has(termKey)) {
          year.semesters.set(termKey, {
            name: term.name,
            termType: term.termType,
            gpa: 0,
            credits: 0,
            courses: []
          })
        }

        const semester = year.semesters.get(termKey)
        semester.courses.push({
          code: grade.enrollment.section.course.code,
          name: grade.enrollment.section.course.title,
          credits: grade.enrollment.section.course.credits,
          grade: grade.grade,
          gradePoints: grade.gradePoints,
          status: grade.status
        })
      })

      // Convert maps to arrays and calculate GPAs
      const years = Array.from(yearMap.values()).map(year => {
        const semesters = Array.from(year.semesters.values()).map(semester => {
          const totalPoints = semester.courses.reduce((sum, course) => sum + (course.gradePoints || 0) * course.credits, 0)
          const totalCredits = semester.courses.reduce((sum, course) => sum + course.credits, 0)
          semester.gpa = totalCredits > 0 ? (totalPoints / totalCredits).toFixed(2) : '0.00'
          semester.credits = totalCredits
          return semester
        })
        year.semesters = semesters
        return year
      })

      return years.sort((a, b) => b.year.localeCompare(a.year))
    })

    const gradeDistribution = computed(() => {
      if (!transcript.value.length) return []

      const distribution = {}
      transcript.value.forEach(grade => {
        const letter = grade.grade
        if (letter) {
          distribution[letter] = (distribution[letter] || 0) + 1
        }
      })

      return Object.entries(distribution)
        .map(([letter, count]) => ({ letter, count }))
        .sort((a, b) => b.count - a.count)
    })

    const totalCourses = computed(() => {
      return transcript.value.length
    })

    const getGradeVariant = (grade) => {
      if (!grade) return 'default'
      const letter = grade.charAt(0)
      if (letter === 'A') return 'success'
      if (letter === 'B') return 'primary'
      if (letter === 'C') return 'warning'
      if (letter === 'D') return 'danger'
      if (letter === 'F') return 'danger'
      return 'default'
    }

    const getGradeColor = (grade) => {
      if (!grade) return 'text-gray-500'
      const letter = grade.charAt(0)
      if (letter === 'A') return 'text-green-600'
      if (letter === 'B') return 'text-blue-600'
      if (letter === 'C') return 'text-yellow-600'
      if (letter === 'D') return 'text-orange-600'
      if (letter === 'F') return 'text-red-600'
      return 'text-gray-500'
    }

    const downloadTranscript = () => {
      toast.info('Transcript download functionality coming soon!')
    }

    return {
      loading,
      academicSummary,
      academicYears,
      gradeDistribution,
      totalCourses,
      getGradeVariant,
      getGradeColor,
      downloadTranscript
    }
  }
}
</script>
