<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Complaints</h1>
        <p class="text-gray-600">View complaints filed about you, staff, and students in departments within your schools</p>
      </div>
    </div>

    <!-- Stats Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
      <div class="card bg-gradient-to-br from-blue-500 to-blue-600 text-white">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-blue-100 text-sm">Total Complaints</p>
            <p class="text-3xl font-bold mt-1">{{ totalComplaints }}</p>
          </div>
          <ExclamationTriangleIcon class="h-12 w-12 text-blue-200" />
        </div>
      </div>

      <div class="card bg-gradient-to-br from-yellow-500 to-yellow-600 text-white">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-yellow-100 text-sm">Pending</p>
            <p class="text-3xl font-bold mt-1">{{ pendingComplaints }}</p>
          </div>
          <ClockIcon class="h-12 w-12 text-yellow-200" />
        </div>
      </div>

      <div class="card bg-gradient-to-br from-purple-500 to-purple-600 text-white">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-purple-100 text-sm">In Progress</p>
            <p class="text-3xl font-bold mt-1">{{ inProgressComplaints }}</p>
          </div>
          <ArrowPathIcon class="h-12 w-12 text-purple-200" />
        </div>
      </div>

      <div class="card bg-gradient-to-br from-green-500 to-green-600 text-white">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-green-100 text-sm">Resolved</p>
            <p class="text-3xl font-bold mt-1">{{ resolvedComplaints }}</p>
          </div>
          <CheckCircleIcon class="h-12 w-12 text-green-200" />
        </div>
      </div>
    </div>

    <!-- Filters -->
    <div class="card">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <select
          v-model="filters.category"
          class="input"
          @change="applyFilters"
        >
          <option value="">All Categories</option>
          <option value="user">User (Student/Staff)</option>
          <option value="university">University</option>
          <option value="branch">Branch (School/College)</option>
          <option value="faculty">Faculty Member</option>
        </select>

        <select
          v-model="filters.status"
          class="input"
          @change="applyFilters"
        >
          <option value="">All Statuses</option>
          <option value="pending">Pending</option>
          <option value="in_progress">In Progress</option>
          <option value="resolved">Resolved</option>
          <option value="dismissed">Dismissed</option>
        </select>

        <input
          v-model="filters.search"
          type="text"
          placeholder="Search by title or description..."
          class="input"
          @input="applyFilters"
        />
      </div>
    </div>

    <!-- Complaints List -->
    <div v-if="loading" class="card text-center py-12">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
      <p class="text-gray-500 mt-4">Loading complaints...</p>
    </div>

    <div v-else-if="filteredComplaints.length === 0" class="card text-center py-12">
      <ExclamationTriangleIcon class="h-16 w-16 text-gray-400 mx-auto mb-4" />
      <h3 class="text-lg font-medium text-gray-900 mb-2">No Complaints Found</h3>
      <p class="text-gray-600 mb-4">
        <span v-if="filters.category || filters.status || filters.search">
          No complaints match your current filters. Try adjusting your search criteria.
        </span>
        <span v-else>
          No complaints have been filed about you, or about staff and students in departments within your schools.
        </span>
      </p>
    </div>

    <div v-else class="space-y-4">
      <div
        v-for="complaint in filteredComplaints"
        :key="complaint.id"
        class="card hover:shadow-lg transition-shadow cursor-pointer"
        @click="viewComplaint(complaint)"
      >
        <div class="flex items-start justify-between">
          <div class="flex-1">
            <div class="flex items-center space-x-3 mb-2">
              <h3 class="text-lg font-semibold text-gray-900">{{ complaint.title }}</h3>
              <span
                :class="getStatusBadgeClass(complaint.status)"
                class="px-2 py-1 text-xs font-medium rounded-full"
              >
                {{ complaint.status_display || complaint.status }}
              </span>
              <span
                :class="getCategoryBadgeClass(complaint.category)"
                class="px-2 py-1 text-xs font-medium rounded-full"
              >
                {{ getCategoryDisplay(complaint.category) }}
              </span>
            </div>
            <p class="text-sm text-gray-600 line-clamp-2">{{ complaint.description }}</p>
            <div class="flex items-center space-x-4 mt-3 text-xs text-gray-500">
              <span>Filed by {{ complaint.complainer_name || 'Unknown' }}</span>
              <span>•</span>
              <span>Filed on {{ formatDate(complaint.created_at) }}</span>
              <span v-if="complaint.updated_at !== complaint.created_at">
                • Updated on {{ formatDate(complaint.updated_at) }}
              </span>
            </div>
          </div>
          <button
            @click.stop="viewComplaint(complaint)"
            class="ml-4 text-indigo-600 hover:text-indigo-900"
          >
            <EyeIcon class="h-5 w-5" />
          </button>
        </div>
      </div>
    </div>


    <!-- View Complaint Modal -->
    <div
      v-if="showViewModal && selectedComplaint"
      class="fixed inset-0 z-50 overflow-y-auto"
      @click.self="closeViewModal"
    >
      <div class="flex items-center justify-center min-h-screen px-4">
        <div class="fixed inset-0 bg-black bg-opacity-50"></div>
        <div class="relative bg-white rounded-lg shadow-xl max-w-3xl w-full max-h-[90vh] overflow-y-auto">
          <div class="sticky top-0 bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
            <h2 class="text-xl font-bold text-gray-900">{{ selectedComplaint.title }}</h2>
            <button
              @click="closeViewModal"
              class="text-gray-400 hover:text-gray-600"
            >
              <XMarkIcon class="h-6 w-6" />
            </button>
          </div>

          <div class="p-6 space-y-6">
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-semibold text-gray-700 mb-1">Category</label>
                <span
                  :class="getCategoryBadgeClass(selectedComplaint.category)"
                  class="inline-block px-3 py-1 text-sm font-medium rounded-full"
                >
                  {{ getCategoryDisplay(selectedComplaint.category) }}
                </span>
              </div>

              <div>
                <label class="block text-sm font-semibold text-gray-700 mb-1">Status</label>
                <span
                  :class="getStatusBadgeClass(selectedComplaint.status)"
                  class="inline-block px-3 py-1 text-sm font-medium rounded-full"
                >
                  {{ selectedComplaint.status_display || selectedComplaint.status }}
                </span>
              </div>
            </div>

            <div>
              <label class="block text-sm font-semibold text-gray-700 mb-2">Description</label>
              <p class="text-sm text-gray-900 whitespace-pre-wrap bg-gray-50 p-4 rounded-lg">
                {{ selectedComplaint.description }}
              </p>
            </div>

            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-semibold text-gray-700 mb-1">Filed By</label>
                <p class="text-sm text-gray-900">{{ selectedComplaint.complainer_name || 'N/A' }}</p>
              </div>

              <div v-if="selectedComplaint.target_faculty">
                <label class="block text-sm font-semibold text-gray-700 mb-1">Target Faculty</label>
                <p class="text-sm text-gray-900">{{ selectedComplaint.target_faculty?.full_name || selectedComplaint.target_faculty }}</p>
              </div>

              <div v-if="selectedComplaint.target_user">
                <label class="block text-sm font-semibold text-gray-700 mb-1">Target User</label>
                <p class="text-sm text-gray-900">{{ selectedComplaint.target_user?.get_full_name || selectedComplaint.target_user }}</p>
              </div>

              <div v-if="selectedComplaint.target_school">
                <label class="block text-sm font-semibold text-gray-700 mb-1">Target School</label>
                <p class="text-sm text-gray-900">{{ selectedComplaint.target_school?.name || selectedComplaint.target_school }}</p>
              </div>

              <div>
                <label class="block text-sm font-semibold text-gray-700 mb-1">Created</label>
                <p class="text-sm text-gray-900">{{ formatDate(selectedComplaint.created_at) }}</p>
              </div>
            </div>

            <div v-if="selectedComplaint.evidence">
              <label class="block text-sm font-semibold text-gray-700 mb-2">Evidence</label>
              <a
                :href="selectedComplaint.evidence"
                target="_blank"
                class="text-indigo-600 hover:text-indigo-900 text-sm"
              >
                View Evidence File →
              </a>
            </div>

            <div class="flex justify-end pt-4 border-t">
              <button
                @click="closeViewModal"
                class="btn btn-secondary"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import {
  ExclamationTriangleIcon,
  ClockIcon,
  ArrowPathIcon,
  CheckCircleIcon,
  EyeIcon,
  XMarkIcon
} from '@heroicons/vue/24/outline'

const authStore = useAuthStore()

// API helper functions using fetch
const apiGet = async (url) => {
  const response = await fetch(`/api${url}`, {
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json'
    }
  })
  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`)
  }
  return { data: await response.json(), status: response.status }
}

const apiPost = async (url, data, config = {}) => {
  const isFormData = data instanceof FormData
  const response = await fetch(`/api${url}`, {
    method: 'POST',
    credentials: 'include',
    headers: isFormData
      ? {}
      : {
          'Content-Type': 'application/json'
        },
    body: isFormData ? data : JSON.stringify(data)
  })
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw { response: { data: errorData }, status: response.status }
  }
  return { data: await response.json(), status: response.status }
}

const complaints = ref([])
const loading = ref(true)
const showViewModal = ref(false)
const selectedComplaint = ref(null)

const filters = reactive({
  category: '',
  status: '',
  search: ''
})

// Removed formData, errors, and option arrays - faculty only views complaints, doesn't file them

// Get current faculty profile ID for filtering
const currentFacultyId = computed(() => {
  return authStore.user?.faculty_profile?.id
})

// Filter complaints to show those ABOUT the faculty member or their school's departments
// The backend already filters these following the hierarchy: Faculty → School → Department
// The backend returns complaints where:
// - target_faculty = current faculty, OR
// - target_user is staff/student in departments within their schools, OR
// - target_school is their school
const myComplaints = computed(() => {
  // Backend handles all filtering based on Faculty → School → Department hierarchy
  return complaints.value
})

const filteredComplaints = computed(() => {
  // Start with only the faculty member's complaints
  let filtered = [...myComplaints.value]

  // Apply additional filters
  if (filters.category) {
    filtered = filtered.filter(c => c.category === filters.category)
  }

  if (filters.status) {
    filtered = filtered.filter(c => c.status === filters.status)
  }

  if (filters.search) {
    const searchLower = filters.search.toLowerCase()
    filtered = filtered.filter(
      c =>
        c.title.toLowerCase().includes(searchLower) ||
        c.description.toLowerCase().includes(searchLower)
    )
  }

  return filtered
})

const totalComplaints = computed(() => myComplaints.value.length)
const pendingComplaints = computed(() =>
  myComplaints.value.filter(c => c.status === 'pending').length
)
const inProgressComplaints = computed(() =>
  myComplaints.value.filter(c => c.status === 'in_progress').length
)
const resolvedComplaints = computed(() =>
  myComplaints.value.filter(c => c.status === 'resolved').length
)

const fetchComplaints = async () => {
  loading.value = true
  try {
    const params = new URLSearchParams()
    if (filters.category) params.append('category', filters.category)
    if (filters.status) params.append('status', filters.status)
    if (filters.search) params.append('search', filters.search)

    const response = await apiGet(`/complaints/?${params.toString()}`)
    complaints.value = response.data.results || response.data || []
  } catch (error) {
    console.error('Error fetching complaints:', error)
  } finally {
    loading.value = false
  }
}

// Removed fetch functions for creating complaints - faculty only views complaints

const applyFilters = () => {
  fetchComplaints()
}

// Removed category change and file change handlers - faculty only views complaints

// Removed handleCreateComplaint - faculty only views complaints about them

const viewComplaint = complaint => {
  selectedComplaint.value = complaint
  showViewModal.value = true
}

// Removed closeCreateModal - faculty only views complaints

const closeViewModal = () => {
  showViewModal.value = false
  selectedComplaint.value = null
}

const getCategoryDisplay = category => {
  const categories = {
    user: 'User',
    university: 'University',
    branch: 'Branch',
    faculty: 'Faculty'
  }
  return categories[category] || category
}

const getCategoryBadgeClass = category => {
  const classes = {
    user: 'bg-yellow-100 text-yellow-800',
    university: 'bg-red-100 text-red-800',
    branch: 'bg-blue-100 text-blue-800',
    faculty: 'bg-indigo-100 text-indigo-800'
  }
  return classes[category] || 'bg-gray-100 text-gray-800'
}

const getStatusBadgeClass = status => {
  const classes = {
    pending: 'bg-yellow-100 text-yellow-800',
    in_progress: 'bg-blue-100 text-blue-800',
    resolved: 'bg-green-100 text-green-800',
    dismissed: 'bg-gray-100 text-gray-800'
  }
  return classes[status] || 'bg-gray-100 text-gray-800'
}

const formatDate = dateString => {
  if (!dateString) return 'N/A'
  const date = new Date(dateString)
  return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { timeStyle: 'short' })
}

onMounted(() => {
  fetchComplaints()
})
</script>

