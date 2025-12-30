<template>
  <div class="space-y-6">
    <!-- Success Message -->
    <div v-if="successMessage" class="bg-green-50 border border-green-200 rounded-md p-4">
      <div class="flex">
        <div class="flex-shrink-0">
          <svg class="h-5 w-5 text-green-400" viewBox="0 0 20 20" fill="currentColor">
            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
          </svg>
        </div>
        <div class="ml-3">
          <p class="text-sm font-medium text-green-800">{{ successMessage }}</p>
        </div>
      </div>
    </div>

    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Enrollments</h1>
        <p class="text-gray-600">Manage student course enrollments</p>
      </div>
      <div class="flex space-x-3">
        <Button variant="secondary" @click="refetchEnrollments" :loading="loading">Refresh</Button>
      </div>
    </div>

    <!-- Stats Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
      <StatsCard title="Total Enrollments" :value="enrollments.length" icon="users" color="blue" />
      <StatsCard title="Active" :value="activeEnrollments" icon="check-circle" color="green" />
      <StatsCard title="Dropped" :value="droppedEnrollments" icon="x-circle" color="red" />
      <StatsCard title="Completed" :value="completedEnrollments" icon="academic-cap" color="purple" />
    </div>

    <!-- Filters -->
    <Card>
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Select v-model="filters.termId" label="Filter by Term" :options="termOptions" placeholder="All Terms" />
        <Select v-model="filters.status" label="Filter by Status" :options="statusOptions" placeholder="All Statuses" />
        <div class="flex items-end">
          <Button variant="outline" @click="clearFilters" class="w-full">Clear Filters</Button>
        </div>
      </div>
    </Card>

    <!-- Enrollments Table -->
    <Card>
      <DataTable :columns="columns" :data="filteredEnrollments" :loading="loading" :actions="actions" />
    </Card>

    <!-- View Details Modal -->
    <Modal :is-open="!!viewingEnrollment" title="Enrollment Details" size="lg" @close="viewingEnrollment = null">
      <div v-if="viewingEnrollment" class="space-y-4">
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="text-sm font-medium text-gray-500">Student</label>
            <p class="text-gray-900">{{ viewingEnrollment.student?.user?.firstName }} {{ viewingEnrollment.student?.user?.lastName }}</p>
            <p class="text-sm text-gray-500">{{ viewingEnrollment.student?.studentId }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Course</label>
            <p class="text-gray-900">{{ viewingEnrollment.section?.course?.code }} - {{ viewingEnrollment.section?.course?.title }}</p>
            <p class="text-sm text-gray-500">Section {{ viewingEnrollment.section?.sectionNumber }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Term</label>
            <p class="text-gray-900">{{ viewingEnrollment.section?.term?.name }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Enrollment Date</label>
            <p class="text-gray-900">{{ formatDate(viewingEnrollment.enrollmentDate) }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Status</label>
            <p class="text-gray-900">{{ viewingEnrollment.status }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Grade</label>
            <p class="text-gray-900">{{ viewingEnrollment.grade || 'Not graded' }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Grade Points</label>
            <p class="text-gray-900">{{ viewingEnrollment.gradePoints || 'N/A' }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Earned Credits</label>
            <p class="text-gray-900">{{ viewingEnrollment.earnedCredits || '0' }}</p>
          </div>
        </div>
      </div>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, computed, watch } from 'vue'
import { useQuery } from '@vue/apollo-composable'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Select from '@/components/ui/Select.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import StatsCard from '@/components/ui/StatsCard.vue'
import { GET_ALL_ENROLLMENTS, GET_ALL_ACADEMIC_TERMS } from '@/graphql/queries'

export default {
  name: 'Enrollments',
  components: { Card, Button, Select, Modal, DataTable, StatsCard },
  setup() {
    const viewingEnrollment = ref(null)
    const successMessage = ref('')

    const filters = reactive({
      termId: '',
      status: ''
    })

    // GraphQL Queries
    const { result, loading, error, refetch: refetchEnrollments } = useQuery(GET_ALL_ENROLLMENTS)
    const { result: termsResult } = useQuery(GET_ALL_ACADEMIC_TERMS)

    const enrollments = computed(() => result.value?.allEnrollments || [])
    const terms = computed(() => termsResult.value?.allAcademicTerms || [])

    const termOptions = computed(() => [
      { value: '', label: 'All Terms' },
      ...terms.value.map(t => ({ value: t.id, label: t.name }))
    ])

    const statusOptions = [
      { value: '', label: 'All Statuses' },
      { value: 'ENROLLED', label: 'Enrolled' },
      { value: 'DROPPED', label: 'Dropped' },
      { value: 'COMPLETED', label: 'Completed' },
      { value: 'WITHDRAWN', label: 'Withdrawn' }
    ]

    const activeEnrollments = computed(() => enrollments.value.filter(e => e.status === 'ENROLLED').length)
    const droppedEnrollments = computed(() => enrollments.value.filter(e => e.status === 'DROPPED').length)
    const completedEnrollments = computed(() => enrollments.value.filter(e => e.status === 'COMPLETED').length)

    const filteredEnrollments = computed(() => {
      let filtered = enrollments.value
      if (filters.termId) {
        filtered = filtered.filter(e => e.section?.term?.id === filters.termId)
      }
      if (filters.status) {
        filtered = filtered.filter(e => e.status === filters.status)
      }
      return filtered
    })

    const clearFilters = () => {
      filters.termId = ''
      filters.status = ''
    }

    watch(error, (err) => {
      if (err) console.error('GraphQL Error:', err)
    })

    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' })
    }

    const columns = [
      {
        key: 'student',
        header: 'Student',
        render: (value) => `
          <div>
            <div class="font-medium text-gray-900">${value?.user?.firstName} ${value?.user?.lastName}</div>
            <div class="text-sm text-gray-500">${value?.studentId}</div>
          </div>
        `
      },
      {
        key: 'section',
        header: 'Course',
        render: (value) => `
          <div>
            <div class="font-medium text-gray-900">${value?.course?.code} - ${value?.course?.title}</div>
            <div class="text-sm text-gray-500">${value?.term?.name} - Section ${value?.sectionNumber}</div>
          </div>
        `
      },
      { key: 'enrollmentDate', header: 'Enrolled', render: (value) => formatDate(value) },
      { key: 'grade', header: 'Grade', render: (value) => value || '<span class="text-gray-400">Not graded</span>' },
      { key: 'earnedCredits', header: 'Credits', render: (value) => value || '0' },
      {
        key: 'status',
        header: 'Status',
        render: (value) => {
          const colors = { ENROLLED: 'green', DROPPED: 'red', COMPLETED: 'blue', WITHDRAWN: 'gray' }
          const color = colors[value] || 'gray'
          return `<span class="px-2 py-1 text-xs font-semibold rounded-full bg-${color}-100 text-${color}-800">${value}</span>`
        }
      }
    ]

    const actions = (enrollment) => `
      <div class="flex space-x-2">
        <button onclick="viewEnrollment('${enrollment.id}')" class="text-indigo-600 hover:text-indigo-900 font-medium">View</button>
      </div>
    `

    const viewEnrollment = (id) => {
      const enrollment = enrollments.value.find(e => e.id === id)
      if (enrollment) {
        viewingEnrollment.value = enrollment
      }
    }

    window.viewEnrollment = viewEnrollment

    return {
      enrollments,
      filteredEnrollments,
      loading,
      viewingEnrollment,
      successMessage,
      filters,
      termOptions,
      statusOptions,
      activeEnrollments,
      droppedEnrollments,
      completedEnrollments,
      columns,
      actions,
      formatDate,
      clearFilters,
      refetchEnrollments
    }
  }
}
</script>

