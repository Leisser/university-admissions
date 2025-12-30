<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Degree Progress</h1>
        <p class="text-gray-600">Track your progress towards degree completion</p>
      </div>
      <div class="flex items-center space-x-3">
        <Button variant="outline" size="sm" @click="runAudit">
          <ArrowPathIcon class="h-4 w-4 mr-2" />
          Refresh Audit
        </Button>
        <Button variant="outline" size="sm" @click="exportProgress">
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
          <h4 class="text-sm font-medium text-red-800">Error Loading Degree Progress</h4>
          <p class="text-sm text-red-700">{{ error.message }}</p>
        </div>
      </div>
    </div>

    <!-- Degree Progress Content -->
    <div v-else-if="progress" class="space-y-6">
      <!-- Program Info -->
      <Card>
        <div class="p-6">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-xl font-bold text-gray-900">
                {{ progress.programVersion.program.name }}
              </h2>
              <p class="text-sm text-gray-600">
                {{ progress.programVersion.program.degree }} • 
                Version {{ progress.programVersion.versionNumber }}
              </p>
            </div>
            <div class="text-right">
              <div class="text-3xl font-bold text-primary-600">
                {{ progress.percentComplete }}%
              </div>
              <p class="text-sm text-gray-600">Complete</p>
            </div>
          </div>

          <!-- Overall Progress Bar -->
          <div class="mt-6">
            <div class="flex justify-between text-sm text-gray-600 mb-2">
              <span>Overall Progress</span>
              <span>{{ progress.totalCreditsEarned }} / {{ progress.totalCreditsRequired }} credits</span>
            </div>
            <div class="w-full bg-gray-200 rounded-full h-4">
              <div
                class="bg-primary-600 h-4 rounded-full transition-all duration-500"
                :style="{ width: `${progress.percentComplete}%` }"
              ></div>
            </div>
          </div>
        </div>
      </Card>

      <!-- Stats Grid -->
      <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-success-100 rounded-lg">
                <CheckCircleIcon class="h-6 w-6 text-success-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Credits Earned</p>
                <p class="text-2xl font-bold text-gray-900">{{ progress.totalCreditsEarned }}</p>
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
                <p class="text-sm font-medium text-gray-600">In Progress</p>
                <p class="text-2xl font-bold text-gray-900">{{ progress.totalCreditsInProgress }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-info-100 rounded-lg">
                <AcademicCapIcon class="h-6 w-6 text-info-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Remaining</p>
                <p class="text-2xl font-bold text-gray-900">{{ progress.totalCreditsRemaining }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-primary-100 rounded-lg">
                <ChartBarIcon class="h-6 w-6 text-primary-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Cumulative GPA</p>
                <p class="text-2xl font-bold text-gray-900">{{ progress.cumulativeGpa?.toFixed(2) || 'N/A' }}</p>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- GPA Info -->
      <Card>
        <div class="p-6">
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Academic Performance</h3>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <p class="text-sm text-gray-600 mb-2">Cumulative GPA</p>
              <div class="flex items-center">
                <div class="text-3xl font-bold text-gray-900">
                  {{ progress.cumulativeGpa?.toFixed(2) || 'N/A' }}
                </div>
                <div class="ml-4">
                  <span
                    :class="[
                      'px-3 py-1 rounded-full text-sm font-medium',
                      getGPAStatusClass(progress.cumulativeGpa)
                    ]"
                  >
                    {{ getGPAStatus(progress.cumulativeGpa) }}
                  </span>
                </div>
              </div>
            </div>
            <div>
              <p class="text-sm text-gray-600 mb-2">Major GPA</p>
              <div class="text-3xl font-bold text-gray-900">
                {{ progress.majorGpa?.toFixed(2) || 'N/A' }}
              </div>
            </div>
          </div>
        </div>
      </Card>

      <!-- Requirements Progress -->
      <Card>
        <div class="p-6">
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Requirements Progress</h3>
          <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div class="text-center p-4 bg-success-50 rounded-lg">
              <div class="text-3xl font-bold text-success-600">{{ progress.requirementsMet }}</div>
              <p class="text-sm text-gray-600 mt-1">Requirements Met</p>
            </div>
            <div class="text-center p-4 bg-warning-50 rounded-lg">
              <div class="text-3xl font-bold text-warning-600">{{ progress.requirementsInProgress }}</div>
              <p class="text-sm text-gray-600 mt-1">In Progress</p>
            </div>
            <div class="text-center p-4 bg-gray-50 rounded-lg">
              <div class="text-3xl font-bold text-gray-600">{{ progress.requirementsRemaining }}</div>
              <p class="text-sm text-gray-600 mt-1">Remaining</p>
            </div>
          </div>
        </div>
      </Card>

      <!-- Graduation Info -->
      <Card>
        <div class="p-6">
          <h3 class="text-lg font-semibold text-gray-900 mb-4">Graduation Information</h3>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <p class="text-sm text-gray-600 mb-2">Projected Graduation Date</p>
              <p class="text-lg font-medium text-gray-900">
                {{ formatDate(progress.projectedGraduationDate) }}
              </p>
            </div>
            <div>
              <p class="text-sm text-gray-600 mb-2">On Track Status</p>
              <div class="flex items-center">
                <span
                  :class="[
                    'px-3 py-1 rounded-full text-sm font-medium',
                    progress.isOnTrack ? 'bg-success-100 text-success-800' : 'bg-warning-100 text-warning-800'
                  ]"
                >
                  {{ progress.isOnTrack ? 'On Track' : 'Behind Schedule' }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </Card>

      <!-- Last Updated -->
      <div class="text-center text-sm text-gray-500">
        Last updated: {{ formatDate(progress.lastUpdated) }}
      </div>
    </div>

    <!-- Empty State -->
    <div v-else class="text-center py-12">
      <AcademicCapIcon class="h-16 w-16 text-gray-400 mx-auto mb-4" />
      <h3 class="text-lg font-medium text-gray-900 mb-2">No Degree Progress Data</h3>
      <p class="text-gray-600 mb-6">Degree progress information is not available yet.</p>
      <Button variant="primary" @click="runAudit">
        Run Degree Audit
      </Button>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { useQuery, useMutation } from '@vue/apollo-composable'
import { useToast } from 'vue-toastification'
import { GET_MY_DEGREE_PROGRESS } from '@/graphql/queries'
import { RUN_DEGREE_AUDIT } from '@/graphql/mutations'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import {
  AcademicCapIcon,
  CheckCircleIcon,
  ClockIcon,
  ChartBarIcon,
  ExclamationTriangleIcon,
  ArrowDownTrayIcon,
  ArrowPathIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'DegreeProgress',
  components: {
    Card,
    Button,
    AcademicCapIcon,
    CheckCircleIcon,
    ClockIcon,
    ChartBarIcon,
    ExclamationTriangleIcon,
    ArrowDownTrayIcon,
    ArrowPathIcon
  },
  setup() {
    const toast = useToast()
    const programVersionId = ref(null) // This should come from user's enrollment

    // Fetch degree progress
    const { result, loading, error, refetch } = useQuery(
      GET_MY_DEGREE_PROGRESS,
      () => ({
        programVersionId: programVersionId.value
      }),
      {
        fetchPolicy: 'cache-and-network'
      }
    )

    const progress = computed(() => {
      return result.value?.myDegreeProgress
    })

    // Run degree audit mutation
    const { mutate: runDegreeAuditMutation } = useMutation(RUN_DEGREE_AUDIT)

    const runAudit = async () => {
      if (!programVersionId.value && !progress.value?.programVersion?.id) {
        toast.warning('No program version selected')
        return
      }

      try {
        const result = await runDegreeAuditMutation({
          programVersionId: programVersionId.value || progress.value.programVersion.id
        })

        if (result.data?.runDegreeAudit?.success) {
          toast.success(result.data.runDegreeAudit.message || 'Degree audit completed successfully')
          await refetch()
        } else {
          toast.error(result.data?.runDegreeAudit?.message || 'Failed to run degree audit')
        }
      } catch (err) {
        console.error('Error running degree audit:', err)
        toast.error('An error occurred while running the degree audit')
      }
    }

    const exportProgress = () => {
      toast.info('Export functionality coming soon!')
    }

    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    }

    const getGPAStatus = (gpa) => {
      if (!gpa) return 'N/A'
      if (gpa >= 3.5) return 'Excellent'
      if (gpa >= 3.0) return 'Good'
      if (gpa >= 2.5) return 'Satisfactory'
      if (gpa >= 2.0) return 'Fair'
      return 'Below Standard'
    }

    const getGPAStatusClass = (gpa) => {
      if (!gpa) return 'bg-gray-100 text-gray-800'
      if (gpa >= 3.5) return 'bg-success-100 text-success-800'
      if (gpa >= 3.0) return 'bg-info-100 text-info-800'
      if (gpa >= 2.5) return 'bg-warning-100 text-warning-800'
      return 'bg-red-100 text-red-800'
    }

    return {
      loading,
      error,
      progress,
      runAudit,
      exportProgress,
      formatDate,
      getGPAStatus,
      getGPAStatusClass
    }
  }
}
</script>

