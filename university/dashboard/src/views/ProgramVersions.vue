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
        <h1 class="text-2xl font-bold text-gray-900">Program Versions</h1>
        <p class="text-gray-600">Manage program curriculum versions</p>
      </div>
      <div class="flex space-x-3">
        <Button variant="secondary" @click="refetchVersions" :loading="loading">Refresh</Button>
      </div>
    </div>

    <!-- Program Versions Table -->
    <Card>
      <DataTable :columns="columns" :data="programVersions" :loading="loading" :actions="actions" />
    </Card>

    <!-- View Details Modal -->
    <Modal :is-open="!!viewingVersion" title="Program Version Details" size="lg" @close="viewingVersion = null">
      <div v-if="viewingVersion" class="space-y-4">
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="text-sm font-medium text-gray-500">Program</label>
            <p class="text-gray-900">{{ viewingVersion.program?.name }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Version Number</label>
            <p class="text-gray-900">{{ viewingVersion.versionNumber }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Degree Type</label>
            <p class="text-gray-900">{{ viewingVersion.program?.degreeType }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Effective Date</label>
            <p class="text-gray-900">{{ formatDate(viewingVersion.effectiveDate) }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">End Date</label>
            <p class="text-gray-900">{{ formatDate(viewingVersion.endDate) || 'N/A' }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Total Credits Required</label>
            <p class="text-gray-900">{{ viewingVersion.totalCreditsRequired }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Minimum GPA</label>
            <p class="text-gray-900">{{ viewingVersion.minGpa || 'N/A' }}</p>
          </div>
          <div>
            <label class="text-sm font-medium text-gray-500">Max Years to Complete</label>
            <p class="text-gray-900">{{ viewingVersion.maxYearsToComplete || 'N/A' }}</p>
          </div>
        </div>
        <div v-if="viewingVersion.description">
          <label class="text-sm font-medium text-gray-500">Description</label>
          <p class="text-gray-900">{{ viewingVersion.description }}</p>
        </div>
      </div>
    </Modal>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { useQuery } from '@vue/apollo-composable'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import { GET_ALL_PROGRAM_VERSIONS } from '@/graphql/queries'

export default {
  name: 'ProgramVersions',
  components: { Card, Button, Modal, DataTable },
  setup() {
    const viewingVersion = ref(null)
    const successMessage = ref('')

    // GraphQL Query
    const { result, loading, error, refetch: refetchVersions } = useQuery(GET_ALL_PROGRAM_VERSIONS)

    const programVersions = computed(() => result.value?.allProgramVersions || [])

    watch(error, (err) => {
      if (err) console.error('GraphQL Error:', err)
    })

    const formatDate = (dateString) => {
      if (!dateString) return null
      return new Date(dateString).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' })
    }

    const columns = [
      {
        key: 'program',
        header: 'Program',
        render: (value, row) => `
          <div>
            <div class="font-medium text-gray-900">${value?.name}</div>
            <div class="text-sm text-gray-500">${value?.code} - ${value?.degreeType}</div>
          </div>
        `
      },
      { key: 'versionNumber', header: 'Version', render: (value) => `<span class="font-semibold text-indigo-600">v${value}</span>` },
      { key: 'effectiveDate', header: 'Effective Date', render: (value) => formatDate(value) },
      { key: 'totalCreditsRequired', header: 'Credits Required', render: (value) => `<span class="font-semibold">${value}</span>` },
      {
        key: 'isActive',
        header: 'Status',
        render: (value) => value
          ? '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">Active</span>'
          : '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-gray-100 text-gray-800">Inactive</span>'
      }
    ]

    const actions = (version) => `
      <div class="flex space-x-2">
        <button onclick="viewVersion('${version.id}')" class="text-indigo-600 hover:text-indigo-900 font-medium">View</button>
      </div>
    `

    const viewVersion = (id) => {
      const version = programVersions.value.find(v => v.id === id)
      if (version) {
        viewingVersion.value = version
      }
    }

    window.viewVersion = viewVersion

    return {
      programVersions,
      loading,
      viewingVersion,
      successMessage,
      columns,
      actions,
      formatDate,
      refetchVersions
    }
  }
}
</script>

