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
      <p class="text-gray-500">Loading students...</p>
    </div>

    <div v-else>
      <!-- Course Info -->
      <div class="card bg-gradient-to-r from-green-500 to-emerald-600 text-white">
        <h1 class="text-2xl font-bold mb-2">Grade Submission</h1>
        <p v-if="roster.length > 0" class="text-lg">
          {{ roster[0].section.course.code }} - {{ roster[0].section.course.title }}
        </p>
      </div>

      <!-- Success Message -->
      <div v-if="successMessage" class="bg-green-50 border border-green-200 rounded-md p-4">
        <p class="text-sm text-green-800">{{ successMessage }}</p>
      </div>

      <!-- Error Message -->
      <div v-if="errorMessage" class="bg-red-50 border border-red-200 rounded-md p-4">
        <p class="text-sm text-red-800">{{ errorMessage }}</p>
      </div>

      <!-- Grade Submission Table -->
      <div class="card">
        <div class="mb-4">
          <h3 class="text-lg font-semibold text-gray-900">Submit Grades</h3>
          <p class="text-sm text-gray-600">Enter grades for each student</p>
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
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Grade
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Percentage
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Comments
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Action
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
                <td class="px-6 py-4 whitespace-nowrap">
                  <select
                    v-model="gradeData[enrollment.id].gradeSchemeId"
                    class="input text-sm"
                  >
                    <option value="">Select Grade</option>
                    <option v-for="scheme in gradeSchemes" :key="scheme.id" :value="scheme.id">
                      {{ scheme.letterGrade }} ({{ scheme.gradePoints }})
                    </option>
                  </select>
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <input
                    v-model.number="gradeData[enrollment.id].percentage"
                    type="number"
                    min="0"
                    max="100"
                    step="0.1"
                    placeholder="0-100"
                    class="input text-sm w-24"
                  />
                </td>
                <td class="px-6 py-4">
                  <input
                    v-model="gradeData[enrollment.id].comments"
                    type="text"
                    placeholder="Optional comments"
                    class="input text-sm"
                  />
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <button
                    @click="submitGrade(enrollment)"
                    :disabled="!gradeData[enrollment.id].gradeSchemeId || submitting[enrollment.id]"
                    class="btn btn-primary text-sm disabled:opacity-50"
                  >
                    {{ submitting[enrollment.id] ? 'Submitting...' : 'Submit' }}
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Bulk Actions -->
      <div class="card">
        <h3 class="text-lg font-semibold text-gray-900 mb-4">Bulk Actions</h3>
        <div class="flex space-x-3">
          <button @click="submitAllGrades" :disabled="bulkSubmitting" class="btn btn-success">
            {{ bulkSubmitting ? 'Submitting All...' : 'Submit All Grades' }}
          </button>
          <button @click="exportGrades" class="btn btn-secondary">
            Export Grades
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, reactive } from 'vue'
import { useRoute } from 'vue-router'
import { useQuery, useMutation } from '@vue/apollo-composable'
import { GET_SECTION_ROSTER, GET_ALL_GRADE_SCHEMES } from '@/graphql/queries'
import { SUBMIT_GRADE } from '@/graphql/mutations'

const route = useRoute()
const sectionId = ref(route.params.sectionId)

const successMessage = ref('')
const errorMessage = ref('')
const submitting = reactive({})
const bulkSubmitting = ref(false)

const { result: rosterResult, loading } = useQuery(GET_SECTION_ROSTER, () => ({ sectionId: sectionId.value }), {
  enabled: () => !!sectionId.value
})
const { result: schemesResult } = useQuery(GET_ALL_GRADE_SCHEMES)
const { mutate: submitGradeMutation } = useMutation(SUBMIT_GRADE)

const roster = computed(() => rosterResult.value?.sectionRoster || [])
const gradeSchemes = computed(() => schemesResult.value?.allGradeSchemes || [])

// Initialize grade data for each student
const gradeData = reactive({})
roster.value.forEach(enrollment => {
  if (!gradeData[enrollment.id]) {
    gradeData[enrollment.id] = {
      gradeSchemeId: '',
      percentage: null,
      comments: ''
    }
  }
})

const submitGrade = async (enrollment) => {
  const data = gradeData[enrollment.id]
  if (!data.gradeSchemeId) {
    errorMessage.value = 'Please select a grade'
    return
  }

  submitting[enrollment.id] = true
  errorMessage.value = ''
  successMessage.value = ''

  try {
    const result = await submitGradeMutation({
      enrollmentId: enrollment.id,
      gradeSchemeId: data.gradeSchemeId,
      percentage: data.percentage,
      comments: data.comments
    })

    if (result.data.submitGrade.success) {
      successMessage.value = `Grade submitted for ${enrollment.student.user.firstName} ${enrollment.student.user.lastName}`
    } else {
      errorMessage.value = result.data.submitGrade.message
    }
  } catch (error) {
    errorMessage.value = 'Error submitting grade'
    console.error(error)
  } finally {
    submitting[enrollment.id] = false
  }
}

const submitAllGrades = async () => {
  bulkSubmitting.value = true
  errorMessage.value = ''
  successMessage.value = ''

  let successCount = 0
  for (const enrollment of roster.value) {
    if (gradeData[enrollment.id].gradeSchemeId) {
      await submitGrade(enrollment)
      successCount++
    }
  }

  bulkSubmitting.value = false
  successMessage.value = `Successfully submitted ${successCount} grades`
}

const exportGrades = () => {
  const headers = ['Student ID', 'Name', 'Grade', 'Percentage', 'Comments']
  const rows = roster.value.map(e => [
    e.student.studentId,
    `${e.student.user.firstName} ${e.student.user.lastName}`,
    gradeData[e.id].gradeSchemeId ? gradeSchemes.value.find(g => g.id === gradeData[e.id].gradeSchemeId)?.letterGrade : '',
    gradeData[e.id].percentage || '',
    gradeData[e.id].comments || ''
  ])
  
  const csvContent = [headers, ...rows].map(row => row.join(',')).join('\n')
  const blob = new Blob([csvContent], { type: 'text/csv' })
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'grades.csv'
  a.click()
}
</script>

