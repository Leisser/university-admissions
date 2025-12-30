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
        <h1 class="text-2xl font-bold text-gray-900">Buildings & Rooms</h1>
        <p class="text-gray-600">Manage campus facilities</p>
      </div>
      <div class="flex space-x-3">
        <Button variant="secondary" @click="refetchBuildings" :loading="loading">Refresh</Button>
      </div>
    </div>

    <!-- Buildings Table -->
    <Card>
      <DataTable :columns="columns" :data="buildings" :loading="loading" :actions="actions" />
    </Card>

    <!-- View Rooms Modal -->
    <Modal :is-open="!!viewingBuilding" :title="`Rooms in ${viewingBuilding?.name || ''}`" size="lg" @close="viewingBuilding = null">
      <div v-if="viewingBuilding" class="space-y-4">
        <div class="grid grid-cols-1 gap-3">
          <div v-for="room in viewingBuilding.rooms" :key="room.id" class="border rounded-lg p-4">
            <div class="flex justify-between items-start">
              <div>
                <h4 class="font-semibold text-gray-900">Room {{ room.roomNumber }}</h4>
                <p class="text-sm text-gray-600">Capacity: {{ room.capacity }} students</p>
              </div>
              <span v-if="room.isActive" class="px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">Active</span>
              <span v-else class="px-2 py-1 text-xs font-semibold rounded-full bg-gray-100 text-gray-800">Inactive</span>
            </div>
          </div>
          <div v-if="!viewingBuilding.rooms || viewingBuilding.rooms.length === 0" class="text-center text-gray-500 py-8">
            No rooms found in this building
          </div>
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
import { GET_ALL_BUILDINGS } from '@/graphql/queries'

export default {
  name: 'Buildings',
  components: { Card, Button, Modal, DataTable },
  setup() {
    const viewingBuilding = ref(null)
    const successMessage = ref('')

    // GraphQL Query
    const { result, loading, error, refetch: refetchBuildings } = useQuery(GET_ALL_BUILDINGS)

    const buildings = computed(() => result.value?.allBuildings || [])

    watch(error, (err) => {
      if (err) console.error('GraphQL Error:', err)
    })

    const columns = [
      { key: 'code', header: 'Code', render: (value) => `<span class="font-mono font-semibold text-gray-900">${value}</span>` },
      {
        key: 'name',
        header: 'Building Name',
        render: (value, row) => `
          <div class="flex items-center">
            <div class="w-10 h-10 bg-orange-100 rounded-lg flex items-center justify-center mr-3">
              <svg class="w-5 h-5 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"></path>
              </svg>
            </div>
            <div>
              <div class="font-medium text-gray-900">${value}</div>
              <div class="text-sm text-gray-500">${row.address || 'No address'}</div>
            </div>
          </div>
        `
      },
      { key: 'floors', header: 'Floors', render: (value) => value || 'N/A' },
      { key: 'totalRooms', header: 'Total Rooms', render: (value) => value || '0' },
      {
        key: 'isActive',
        header: 'Status',
        render: (value) => value
          ? '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">Active</span>'
          : '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-gray-100 text-gray-800">Inactive</span>'
      }
    ]

    const actions = (building) => `
      <div class="flex space-x-2">
        <button onclick="viewBuildingRooms('${building.id}')" class="text-indigo-600 hover:text-indigo-900 font-medium">View Rooms</button>
      </div>
    `

    const viewBuildingRooms = (id) => {
      const building = buildings.value.find(b => b.id === id)
      if (building) {
        viewingBuilding.value = building
      }
    }

    window.viewBuildingRooms = viewBuildingRooms

    return {
      buildings,
      loading,
      viewingBuilding,
      successMessage,
      columns,
      actions,
      refetchBuildings
    }
  }
}
</script>

