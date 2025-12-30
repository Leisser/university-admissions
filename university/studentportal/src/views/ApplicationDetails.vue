<template>

    <div class="max-w-6xl mx-auto space-y-6">
      <!-- Header -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-gray-900">Application Details</h1>
          <p class="text-gray-600">Application #{{ application?.application_number }}</p>
        </div>
        <div class="flex items-center space-x-3">
          <Button
            v-if="application?.status === 'draft'"
            variant="primary"
            @click="submitApplication"
            :loading="submitting"
          >
            Submit Application
          </Button>
          <Button
            v-if="application?.status === 'submitted'"
            variant="secondary"
            @click="withdrawApplication"
            :loading="withdrawing"
          >
            Withdraw Application
          </Button>
          <Button variant="outline" @click="$router.back()">
            Back
          </Button>
        </div>
      </div>

      <div v-if="loading" class="flex justify-center py-12">
        <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>

      <div v-else-if="application" class="space-y-6">
        <!-- Application Status -->
        <Card>
          <div class="p-6">
            <div class="flex items-center justify-between">
              <div>
                <h3 class="text-lg font-semibold text-gray-900">{{ application.program.name }}</h3>
                <p class="text-gray-600">{{ application.university.name }} • {{ application.intake.name }}</p>
              </div>
              <div class="text-right">
                <Badge :variant="getStatusVariant(application.status)" size="lg">
                  {{ getStatusText(application.status) }}
                </Badge>
                <p class="text-sm text-gray-500 mt-1">
                  Submitted {{ formatDate(application.submission_date) }}
                </p>
              </div>
            </div>

            <!-- Progress Bar -->
            <div class="mt-6">
              <div class="flex justify-between text-sm text-gray-600 mb-2">
                <span>Application Progress</span>
                <span>{{ application.completion_percentage || 0 }}% Complete</span>
              </div>
              <ProgressBar
                :value="application.completion_percentage || 0"
                :max="100"
                variant="primary"
                size="lg"
              />
            </div>
          </div>
        </Card>

        <!-- Application Timeline -->
        <Card>
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Application Timeline</h3>
          </div>
          <div class="card-body">
            <div class="timeline">
              <div
                v-for="(step, index) in timelineSteps"
                :key="step.id"
                :class="[
                  'timeline-item',
                  step.status === 'completed' ? 'completed' : '',
                  step.status === 'current' ? 'current' : ''
                ]"
              >
                <div class="ml-8">
                  <h4 class="text-sm font-medium text-gray-900">{{ step.title }}</h4>
                  <p class="text-sm text-gray-600">{{ step.description }}</p>
                  <p class="text-xs text-gray-500 mt-1">{{ step.date }}</p>
                </div>
              </div>
            </div>
          </div>
        </Card>

        <!-- Application Information -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <!-- Personal Information -->
          <Card>
            <div class="card-header">
              <h3 class="text-lg font-semibold text-gray-900">Personal Information</h3>
            </div>
            <div class="card-body">
              <div class="space-y-4">
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label class="text-sm font-medium text-gray-600">Full Name</label>
                    <p class="text-gray-900">{{ application.full_name }}</p>
                  </div>
                  <div>
                    <label class="text-sm font-medium text-gray-600">Date of Birth</label>
                    <p class="text-gray-900">{{ formatDate(application.date_of_birth) }}</p>
                  </div>
                </div>
                
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label class="text-sm font-medium text-gray-600">Gender</label>
                    <p class="text-gray-900">{{ application.gender }}</p>
                  </div>
                  <div>
                    <label class="text-sm font-medium text-gray-600">Nationality</label>
                    <p class="text-gray-900">{{ application.nationality }}</p>
                  </div>
                </div>
                
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label class="text-sm font-medium text-gray-600">National ID</label>
                    <p class="text-gray-900">{{ application.national_id }}</p>
                  </div>
                  <div>
                    <label class="text-sm font-medium text-gray-600">Passport Number</label>
                    <p class="text-gray-900">{{ application.passport_number || 'Not provided' }}</p>
                  </div>
                </div>
              </div>
            </div>
          </Card>

          <!-- Contact Information -->
          <Card>
            <div class="card-header">
              <h3 class="text-lg font-semibold text-gray-900">Contact Information</h3>
            </div>
            <div class="card-body">
              <div class="space-y-4">
                <div>
                  <label class="text-sm font-medium text-gray-600">Email Address</label>
                  <p class="text-gray-900">{{ application.email }}</p>
                </div>
                
                <div>
                  <label class="text-sm font-medium text-gray-600">Phone Number</label>
                  <p class="text-gray-900">{{ application.phone_number }}</p>
                </div>
                
                <div>
                  <label class="text-sm font-medium text-gray-600">Address</label>
                  <p class="text-gray-900">
                    {{ application.address }}, {{ application.city }}, {{ application.country }}
                  </p>
                </div>
              </div>
            </div>
          </Card>
        </div>

        <!-- Guardian Information -->
        <Card v-if="application.guardian">
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Guardian Information</h3>
          </div>
          <div class="card-body">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label class="text-sm font-medium text-gray-600">Guardian Name</label>
                <p class="text-gray-900">{{ application.guardian.name }}</p>
              </div>
              <div>
                <label class="text-sm font-medium text-gray-600">Relationship</label>
                <p class="text-gray-900">{{ application.guardian.relationship }}</p>
              </div>
              <div>
                <label class="text-sm font-medium text-gray-600">Email</label>
                <p class="text-gray-900">{{ application.guardian.email }}</p>
              </div>
              <div>
                <label class="text-sm font-medium text-gray-600">Phone</label>
                <p class="text-gray-900">{{ application.guardian.phone }}</p>
              </div>
            </div>
          </div>
        </Card>

        <!-- Documents -->
        <Card>
          <div class="card-header">
            <div class="flex items-center justify-between">
              <h3 class="text-lg font-semibold text-gray-900">Documents</h3>
              <Button
                v-if="application.status === 'draft'"
                size="sm"
                variant="primary"
                @click="$router.push('/documents')"
              >
                Upload Documents
              </Button>
            </div>
          </div>
          <div class="card-body">
            <div v-if="application.documents?.length === 0" class="text-center py-8">
              <DocumentTextIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <p class="text-gray-500">No documents uploaded yet</p>
            </div>
            <div v-else class="space-y-4">
              <div
                v-for="document in application.documents"
                :key="document.id"
                class="flex items-center justify-between p-4 border border-gray-200 rounded-lg"
              >
                <div class="flex items-center">
                  <div class="p-2 bg-primary-100 rounded-lg">
                    <DocumentTextIcon class="h-5 w-5 text-primary-600" />
                  </div>
                  <div class="ml-4">
                    <h4 class="text-sm font-medium text-gray-900">{{ document.name }}</h4>
                    <p class="text-sm text-gray-500">{{ document.document_type }}</p>
                  </div>
                </div>
                <div class="flex items-center space-x-3">
                  <Badge :variant="getDocumentStatusVariant(document.status)">
                    {{ getDocumentStatusText(document.status) }}
                  </Badge>
                  <Button
                    size="sm"
                    variant="outline"
                    @click="viewDocument(document)"
                  >
                    <EyeIcon class="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </Card>

        <!-- Requirements Checklist -->
        <Card>
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Requirements Checklist</h3>
          </div>
          <div class="card-body">
            <div class="space-y-4">
              <div
                v-for="requirement in requirements"
                :key="requirement.id"
                class="flex items-center justify-between p-4 border border-gray-200 rounded-lg"
              >
                <div class="flex items-center">
                  <div :class="[
                    'h-5 w-5 rounded-full flex items-center justify-center mr-3',
                    requirement.completed ? 'bg-success-100 text-success-600' : 'bg-gray-100 text-gray-400'
                  ]">
                    <CheckIcon v-if="requirement.completed" class="h-3 w-3" />
                  </div>
                  <div>
                    <h4 class="text-sm font-medium text-gray-900">{{ requirement.title }}</h4>
                    <p class="text-sm text-gray-500">{{ requirement.description }}</p>
                  </div>
                </div>
                <Badge :variant="requirement.completed ? 'success' : 'warning'">
                  {{ requirement.completed ? 'Completed' : 'Pending' }}
                </Badge>
              </div>
            </div>
          </div>
        </Card>

        <!-- Application Notes -->
        <Card v-if="application.notes">
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Application Notes</h3>
          </div>
          <div class="card-body">
            <p class="text-gray-700">{{ application.notes }}</p>
          </div>
        </Card>
      </div>
    </div>

</template>

<script>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'
import {
  DocumentTextIcon,
  EyeIcon,
  CheckIcon
} from '@heroicons/vue/24/outline'

import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Badge from '@/components/ui/Badge.vue'
import ProgressBar from '@/components/ui/ProgressBar.vue'
import { applicationsAPI } from '@/services/api'
import api from '@/services/api'

export default {
  name: 'ApplicationDetails',
  components: {
    DocumentTextIcon,
    EyeIcon,
    CheckIcon,
    Card,
    Button,
    Badge,
    ProgressBar
  },
  props: {
    id: {
      type: String,
      required: true
    }
  },
  setup(props) {
    const route = useRoute()
    const router = useRouter()
    const toast = useToast()

    // State
    const application = ref(null)
    const loading = ref(true)
    const submitting = ref(false)
    const withdrawing = ref(false)
    const requirements = ref([])
    const timelineSteps = ref([])

    // Methods
    const fetchApplication = async () => {
      loading.value = true
      try {
        const response = await applicationsAPI.getById(props.id)
        application.value = response.data

        // Fetch requirements data (optional - may not exist yet)
        try {
          const requirementsResponse = await api.get(`/admissions/applications/${props.id}/requirements/`)
          requirements.value = requirementsResponse.data || []
        } catch (err) {
          console.log('Requirements endpoint not available')
          requirements.value = []
        }

        // Fetch timeline data (optional - may not exist yet)
        try {
          const timelineResponse = await api.get(`/admissions/applications/${props.id}/timeline/`)
          timelineSteps.value = timelineResponse.data || []
        } catch (err) {
          console.log('Timeline endpoint not available')
          timelineSteps.value = []
        }

      } catch (error) {
        console.error('Failed to fetch application:', error)
        toast.error('Failed to load application details')
        router.push('/applications')
      } finally {
        loading.value = false
      }
    }

    const submitApplication = async () => {
      if (confirm('Are you sure you want to submit this application? You will not be able to make changes after submission.')) {
        submitting.value = true
        try {
          await applicationsAPI.submit(props.id)
          toast.success('Application submitted successfully!')
          fetchApplication()
        } catch (error) {
          console.error('Failed to submit application:', error)
          toast.error('Failed to submit application')
        } finally {
          submitting.value = false
        }
      }
    }

    const withdrawApplication = async () => {
      if (confirm('Are you sure you want to withdraw this application?')) {
        withdrawing.value = true
        try {
          await applicationsAPI.withdraw(props.id)
          toast.success('Application withdrawn successfully!')
          fetchApplication()
        } catch (error) {
          console.error('Failed to withdraw application:', error)
          toast.error('Failed to withdraw application')
        } finally {
          withdrawing.value = false
        }
      }
    }

    const viewDocument = async (document) => {
      try {
        // Implement actual document viewing
        const response = await api.get(`/documents/${document.id}/view/`)
        // Handle document viewing (could open in new tab, modal, etc.)
        window.open(response.data.url, '_blank')
        toast.info(`Viewing document: ${document.name}`)
      } catch (error) {
        console.error('Failed to view document:', error)
        toast.error('Failed to view document')
      }
    }

    const getStatusVariant = (status) => {
      const variants = {
        draft: 'default',
        submitted: 'info',
        under_review: 'warning',
        shortlisted: 'primary',
        accepted: 'success',
        rejected: 'error',
        waitlisted: 'warning'
      }
      return variants[status] || 'default'
    }

    const getStatusText = (status) => {
      const texts = {
        draft: 'Draft',
        submitted: 'Submitted',
        under_review: 'Under Review',
        shortlisted: 'Shortlisted',
        accepted: 'Accepted',
        rejected: 'Rejected',
        waitlisted: 'Waitlisted'
      }
      return texts[status] || status
    }

    const getDocumentStatusVariant = (status) => {
      const variants = {
        uploaded: 'info',
        verified: 'success',
        rejected: 'error'
      }
      return variants[status] || 'default'
    }

    const getDocumentStatusText = (status) => {
      const texts = {
        uploaded: 'Uploaded',
        verified: 'Verified',
        rejected: 'Rejected'
      }
      return texts[status] || status
    }

    const formatDate = (date) => {
      if (!date) return 'Not available'
      return new Date(date).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    }

    onMounted(() => {
      fetchApplication()
    })

    return {
      application,
      loading,
      submitting,
      withdrawing,
      requirements,
      timelineSteps,
      submitApplication,
      withdrawApplication,
      viewDocument,
      getStatusVariant,
      getStatusText,
      getDocumentStatusVariant,
      getDocumentStatusText,
      formatDate
    }
  }
}
</script>
