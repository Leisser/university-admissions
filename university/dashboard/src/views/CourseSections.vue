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
        <h1 class="text-2xl font-bold text-gray-900">Course Sections</h1>
        <p class="text-gray-600">Manage course offerings and sections</p>
      </div>
      <div class="flex space-x-3">
        <Button variant="secondary" @click="refetchSections" :loading="loading">Refresh</Button>
      </div>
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

    <!-- Sections Table -->
    <Card>
      <DataTable :columns="columns" :data="filteredSections" :loading="loading" :actions="actions" />
    </Card>

    <!-- View Details Modal -->
    <Modal :is-open="!!viewingSection" title="Section Details" size="lg" @close="viewingSection = null">
      <div v-if="viewingSection" class="space-y-4">
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="text-sm font-medium text-gray-500">Course</label>
            <p class="text-gray-900">{{ viewingSection.course?.code }} - {{ viewingSection.course?.title }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Section Number</label>
            <p class="text-gray-900">{{ viewingSection.sectionNumber }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">CRN</label>
            <p class="text-gray-900">{{ viewingSection.crn }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Term</label>
            <p class="text-gray-900">{{ viewingSection.term?.name }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Instructor</label>
            <p class="text-gray-900">{{ viewingSection.instructor ? `${viewingSection.instructor.firstName} ${viewingSection.instructor.lastName}` : 'TBA' }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Delivery Mode</label>
            <p class="text-gray-900">{{ viewingSection.deliveryMode }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Capacity</label>
            <p class="text-gray-900">{{ viewingSection.enrolledCount }} / {{ viewingSection.capacity }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Waitlist</label>
            <p class="text-gray-900">{{ viewingSection.waitlistCount }} / {{ viewingSection.waitlistCapacity }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Status</label>
            <p class="text-gray-900">{{ viewingSection.status }}</p>
          </div>
        </div>
        <div v-if="viewingSection.notes">
          <label class="text-sm font-medium text-gray-500">Notes</label>
          <p class="text-gray-900">{{ viewingSection.notes }}</p>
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
import { GET_ALL_COURSE_SECTIONS, GET_ALL_ACADEMIC_TERMS } from '@/graphql/queries'

export default {
  name: 'CourseSections',
  components: { Card, Button, Select, Modal, DataTable },
  setup() {
    const viewingSection = ref(null)
    const successMessage = ref('')

    const filters = reactive({
      termId: '',
      status: ''
    })

    // GraphQL Queries
    const { result, loading, error, refetch: refetchSections } = useQuery(GET_ALL_COURSE_SECTIONS)
    const { result: termsResult } = useQuery(GET_ALL_ACADEMIC_TERMS)

    const sections = computed(() => result.value?.allCourseSections || [])
    const terms = computed(() => termsResult.value?.allAcademicTerms || [])

    const termOptions = computed(() => [
      { value: '', label: 'All Terms' },
      ...terms.value.map(t => ({ value: t.id, label: t.name }))
    ])

    const statusOptions = [
      { value: '', label: 'All Statuses' },
      { value: 'OPEN', label: 'Open' },
      { value: 'CLOSED', label: 'Closed' },
      { value: 'CANCELLED', label: 'Cancelled' }
    ]

    const filteredSections = computed(() => {
      let filtered = sections.value
      if (filters.termId) {
        filtered = filtered.filter(s => s.term?.id === filters.termId)
      }
      if (filters.status) {
        filtered = filtered.filter(s => s.status === filters.status)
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

    const columns = [
      { key: 'crn', header: 'CRN', render: (value) => `<span class="font-mono font-semibold text-gray-900">${value}</span>` },
      {
        key: 'course',
        header: 'Course',
        render: (value, row) => `
          <div>
            <div class="font-medium text-gray-900">${value?.code} - ${value?.title}</div>
            <div class="text-sm text-gray-500">Section ${row.sectionNumber}</div>
          </div>
        `
      },
      { key: 'term', header: 'Term', render: (value) => value?.name || 'N/A' },
      { key: 'instructor', header: 'Instructor', render: (value) => value ? `${value.firstName} ${value.lastName}` : 'TBA' },
      {
        key: 'enrolledCount',
        header: 'Enrollment',
        render: (value, row) => {
          const percentage = (value / row.capacity) * 100
          const color = percentage >= 90 ? 'red' : percentage >= 70 ? 'yellow' : 'green'
          return `<span class="text-${color}-600 font-semibold">${value}/${row.capacity}</span>`
        }
      },
      {
        key: 'status',
        header: 'Status',
        render: (value) => {
          const colors = { OPEN: 'green', CLOSED: 'red', CANCELLED: 'gray' }
          const color = colors[value] || 'gray'
          return `<span class="px-2 py-1 text-xs font-semibold rounded-full bg-${color}-100 text-${color}-800">${value}</span>`
        }
      }
    ]

    const actions = (section) => `
      <div class="flex space-x-2">
        <button onclick="viewSection('${section.id}')" class="text-indigo-600 hover:text-indigo-900 font-medium">View</button>
      </div>
    `

    const viewSection = (id) => {
      const section = sections.value.find(s => s.id === id)
      if (section) {
        viewingSection.value = section
      }
    }

    window.viewSection = viewSection

    return {
      sections,
      filteredSections,
      loading,
      viewingSection,
      successMessage,
      filters,
      termOptions,
      statusOptions,
      columns,
      actions,
      clearFilters,
      refetchSections
    }
  }
}
</script>

