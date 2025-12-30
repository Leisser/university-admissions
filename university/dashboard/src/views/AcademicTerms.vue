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
        <h1 class="text-2xl font-bold text-gray-900">Academic Terms</h1>
        <p class="text-gray-600">Manage academic years and terms</p>
      </div>
      <div class="flex space-x-3">
        <Button variant="secondary" @click="refetchTerms" :loading="loading">Refresh</Button>
      </div>
    </div>

    <!-- Current Term Card -->
    <Card v-if="currentTerm">
      <div class="bg-gradient-to-r from-indigo-500 to-purple-600 rounded-lg p-6 text-white">
        <div class="flex items-center justify-between">
          <div>
            <h3 class="text-lg font-semibold">Current Term</h3>
            <p class="text-2xl font-bold mt-2">{{ currentTerm.name }}</p>
            <p class="text-indigo-100 mt-1">{{ currentTerm.academicYear?.name }}</p>
          </div>
          <div class="text-right">
            <p class="text-sm text-indigo-100">{{ formatDate(currentTerm.startDate) }} - {{ formatDate(currentTerm.endDate) }}</p>
            <span class="inline-block mt-2 px-3 py-1 bg-white text-indigo-600 rounded-full text-sm font-semibold">
              {{ currentTerm.termType }}
            </span>
          </div>
        </div>
      </div>
    </Card>

    <!-- Academic Years Section -->
    <Card>
      <div class="mb-4">
        <h3 class="text-lg font-semibold text-gray-900">Academic Years</h3>
      </div>
      <DataTable :columns="yearColumns" :data="academicYears" :loading="loadingYears" />
    </Card>

    <!-- Academic Terms Section -->
    <Card>
      <div class="mb-4">
        <h3 class="text-lg font-semibold text-gray-900">All Academic Terms</h3>
      </div>
      <DataTable :columns="termColumns" :data="academicTerms" :loading="loading" />
    </Card>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { useQuery } from '@vue/apollo-composable'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import DataTable from '@/components/ui/DataTable.vue'
import { GET_ALL_ACADEMIC_YEARS, GET_ALL_ACADEMIC_TERMS, GET_CURRENT_TERM } from '@/graphql/queries'

export default {
  name: 'AcademicTerms',
  components: { Card, Button, DataTable },
  setup() {
    const successMessage = ref('')

    // GraphQL Queries
    const { result: yearsResult, loading: loadingYears, error: yearsError, refetch: refetchYears } = useQuery(GET_ALL_ACADEMIC_YEARS)
    const { result: termsResult, loading, error, refetch: refetchTerms } = useQuery(GET_ALL_ACADEMIC_TERMS)
    const { result: currentTermResult } = useQuery(GET_CURRENT_TERM)

    const academicYears = computed(() => yearsResult.value?.allAcademicYears || [])
    const academicTerms = computed(() => termsResult.value?.allAcademicTerms || [])
    const currentTerm = computed(() => currentTermResult.value?.currentAcademicTerm || null)

    watch([error, yearsError], ([err1, err2]) => {
      if (err1) console.error('Terms GraphQL Error:', err1)
      if (err2) console.error('Years GraphQL Error:', err2)
    })

    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' })
    }

    const yearColumns = [
      { key: 'code', header: 'Code', render: (value) => `<span class="font-mono font-semibold text-gray-900">${value}</span>` },
      { key: 'name', header: 'Academic Year', render: (value) => `<span class="font-medium text-gray-900">${value}</span>` },
      { key: 'startYear', header: 'Start Year', render: (value) => value },
      { key: 'endYear', header: 'End Year', render: (value) => value },
      {
        key: 'startDate',
        header: 'Period',
        render: (value, row) => `${formatDate(value)} - ${formatDate(row.endDate)}`
      },
      {
        key: 'isActive',
        header: 'Status',
        render: (value) => value
          ? '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">Active</span>'
          : '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-gray-100 text-gray-800">Inactive</span>'
      }
    ]

    const termColumns = [
      { key: 'code', header: 'Code', render: (value) => `<span class="font-mono font-semibold text-gray-900">${value}</span>` },
      {
        key: 'name',
        header: 'Term Name',
        render: (value, row) => `
          <div>
            <div class="font-medium text-gray-900">${value}</div>
            <div class="text-sm text-gray-500">${row.academicYear?.name || 'N/A'}</div>
          </div>
        `
      },
      { key: 'termType', header: 'Type', render: (value) => `<span class="px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800">${value}</span>` },
      {
        key: 'startDate',
        header: 'Period',
        render: (value, row) => `${formatDate(value)} - ${formatDate(row.endDate)}`
      },
      {
        key: 'isActive',
        header: 'Status',
        render: (value) => value
          ? '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">Active</span>'
          : '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-gray-100 text-gray-800">Inactive</span>'
      }
    ]

    return {
      academicYears,
      academicTerms,
      currentTerm,
      loading,
      loadingYears,
      successMessage,
      yearColumns,
      termColumns,
      formatDate,
      refetchTerms,
      refetchYears
    }
  }
}
</script>

