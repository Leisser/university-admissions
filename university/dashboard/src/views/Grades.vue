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
        <h1 class="text-2xl font-bold text-gray-900">Grade Management</h1>
        <p class="text-gray-600">Manage grading scales and schemes</p>
      </div>
      <div class="flex space-x-3">
        <Button variant="secondary" @click="refetchData" :loading="loading">Refresh</Button>
      </div>
    </div>

    <!-- Grade Scales Section -->
    <Card>
      <div class="mb-4">
        <h3 class="text-lg font-semibold text-gray-900">Grade Scales</h3>
        <p class="text-sm text-gray-600">Define grading scales for different programs</p>
      </div>
      <DataTable :columns="scaleColumns" :data="gradeScales" :loading="loadingScales" />
    </Card>

    <!-- Grade Schemes Section -->
    <Card>
      <div class="mb-4">
        <h3 class="text-lg font-semibold text-gray-900">Grade Schemes</h3>
        <p class="text-sm text-gray-600">Define letter grades and their corresponding grade points</p>
      </div>
      <DataTable :columns="schemeColumns" :data="gradeSchemes" :loading="loadingSchemes" />
    </Card>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { useQuery } from '@vue/apollo-composable'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import DataTable from '@/components/ui/DataTable.vue'
import { GET_ALL_GRADE_SCALES, GET_ALL_GRADE_SCHEMES } from '@/graphql/queries'

export default {
  name: 'Grades',
  components: { Card, Button, DataTable },
  setup() {
    const successMessage = ref('')

    // GraphQL Queries
    const { result: scalesResult, loading: loadingScales, error: scalesError, refetch: refetchScales } = useQuery(GET_ALL_GRADE_SCALES)
    const { result: schemesResult, loading: loadingSchemes, error: schemesError, refetch: refetchSchemes } = useQuery(GET_ALL_GRADE_SCHEMES)

    const gradeScales = computed(() => scalesResult.value?.allGradeScales || [])
    const gradeSchemes = computed(() => schemesResult.value?.allGradeSchemes || [])

    const loading = computed(() => loadingScales.value || loadingSchemes.value)

    watch([scalesError, schemesError], ([err1, err2]) => {
      if (err1) console.error('Scales GraphQL Error:', err1)
      if (err2) console.error('Schemes GraphQL Error:', err2)
    })

    const refetchData = async () => {
      await Promise.all([refetchScales(), refetchSchemes()])
    }

    const scaleColumns = [
      { key: 'name', header: 'Scale Name', render: (value) => `<span class="font-medium text-gray-900">${value}</span>` },
      { key: 'scaleType', header: 'Type', render: (value) => `<span class="px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800">${value}</span>` },
      { key: 'description', header: 'Description', render: (value) => value || '<span class="text-gray-400">No description</span>' },
      {
        key: 'isActive',
        header: 'Status',
        render: (value) => value
          ? '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">Active</span>'
          : '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-gray-100 text-gray-800">Inactive</span>'
      }
    ]

    const schemeColumns = [
      {
        key: 'letterGrade',
        header: 'Letter Grade',
        render: (value) => `<span class="font-bold text-lg text-indigo-600">${value}</span>`
      },
      {
        key: 'minPercentage',
        header: 'Percentage Range',
        render: (value, row) => `<span class="font-medium text-gray-900">${value}% - ${row.maxPercentage}%</span>`
      },
      {
        key: 'gradePoints',
        header: 'Grade Points',
        render: (value) => `<span class="font-semibold text-gray-900">${value}</span>`
      },
      {
        key: 'gradeScale',
        header: 'Scale',
        render: (value) => `<span class="text-gray-700">${value?.name || 'N/A'}</span>`
      },
      { key: 'description', header: 'Description', render: (value) => value || '<span class="text-gray-400">N/A</span>' }
    ]

    return {
      gradeScales,
      gradeSchemes,
      loading,
      loadingScales,
      loadingSchemes,
      successMessage,
      scaleColumns,
      schemeColumns,
      refetchData
    }
  }
}
</script>

