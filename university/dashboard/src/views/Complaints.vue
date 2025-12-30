<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Complaints Management</h1>
        <p class="text-gray-600">Report and manage complaints</p>
      </div>
      <Button @click="showCreateModal = true">
        <PlusIcon class="h-4 w-4 mr-2" />
        File Complaint
      </Button>
    </div>

    <!-- Stats Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
      <StatsCard
        title="Total Complaints"
        :value="totalComplaints"
        color="blue"
        :icon="ExclamationTriangleIcon"
      />
      <StatsCard
        title="Pending"
        :value="pendingComplaints"
        color="yellow"
        :icon="ClockIcon"
      />
      <StatsCard
        title="In Progress"
        :value="inProgressComplaints"
        color="purple"
        :icon="ArrowPathIcon"
      />
      <StatsCard
        title="Resolved"
        :value="resolvedComplaints"
        color="green"
        :icon="CheckCircleIcon"
      />
    </div>

    <!-- Filters -->
    <Card>
      <div class="p-6">
        <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Select
            v-model="filters.category"
            label="Category"
            :options="categoryOptions"
            placeholder="All Categories"
          />
          <Select
            v-model="filters.status"
            label="Status"
            :options="statusOptions"
            placeholder="All Statuses"
          />
          <Input
            v-model="filters.search"
            label="Search"
            placeholder="Search by title or description"
          />
          <div class="flex items-end space-x-2">
            <Button @click="applyFilters" class="flex-1">Apply Filters</Button>
            <Button variant="secondary" @click="clearFilters">Clear</Button>
          </div>
        </div>
      </div>
    </Card>

    <!-- Complaints Table -->
    <Card>
      <div v-if="loading" class="text-center py-8">
        <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600 mx-auto"></div>
        <p class="text-gray-500 mt-2">Loading complaints...</p>
      </div>

      <div v-else-if="filteredComplaints.length === 0" class="text-center py-8">
        <ExclamationTriangleIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
        <p class="text-gray-500">No complaints found</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Title
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Category
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Complainer
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Status
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Created
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                Actions
              </th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr v-for="complaint in filteredComplaints" :key="complaint.id">
              <td class="px-6 py-4">
                <div class="text-sm font-medium text-gray-900">{{ complaint.title }}</div>
                <div class="text-sm text-gray-500 truncate max-w-xs">
                  {{ complaint.description }}
                </div>
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <Badge :variant="getCategoryVariant(complaint.category)">
                  {{ getCategoryDisplay(complaint.category) }}
                </Badge>
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm text-gray-900">{{ complaint.complainer_name || 'N/A' }}</div>
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <Badge :variant="getStatusVariant(complaint.status)">
                  {{ complaint.status_display || complaint.status }}
                </Badge>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ formatDate(complaint.created_at) }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                <button
                  @click="viewComplaint(complaint)"
                  class="text-indigo-600 hover:text-indigo-900 mr-3"
                >
                  View
                </button>
                <button
                  v-if="isStaff"
                  @click="editComplaint(complaint)"
                  class="text-gray-600 hover:text-gray-900"
                >
                  Update Status
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </Card>

    <!-- Create Complaint Modal -->
    <Modal
      :is-open="showCreateModal"
      title="File a Complaint"
      size="lg"
      @close="closeCreateModal"
    >
      <form @submit.prevent="handleCreateComplaint" class="space-y-4">
        <Select
          v-model="formData.category"
          label="Category"
          :options="categoryOptions.filter(opt => opt.value !== '')"
          placeholder="Select Category"
          :error="errors.category"
          required
        />

        <Input
          v-model="formData.title"
          label="Title"
          placeholder="Brief summary of your complaint"
          :error="errors.title"
          required
        />

        <Textarea
          v-model="formData.description"
          label="Description"
          placeholder="Provide detailed information about your complaint"
          :error="errors.description"
          :rows="5"
          required
        />

        <!-- Dynamic target field based on category -->
        <Select
          v-if="formData.category === 'user'"
          v-model="formData.target_user"
          label="Target User"
          :options="userOptions"
          placeholder="Select User"
          :error="errors.target_user"
        />

        <Select
          v-if="formData.category === 'university'"
          v-model="formData.target_university"
          label="Target University"
          :options="universityOptions"
          placeholder="Select University"
          :error="errors.target_university"
        />

        <Select
          v-if="formData.category === 'branch'"
          v-model="formData.target_school"
          label="Target School/Branch"
          :options="schoolOptions"
          placeholder="Select School"
          :error="errors.target_school"
        />

        <Select
          v-if="formData.category === 'faculty'"
          v-model="formData.target_faculty"
          label="Target Faculty Member"
          :options="facultyOptions"
          placeholder="Select Faculty Member"
          :error="errors.target_faculty"
        />

        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-2">
            Evidence (Optional)
          </label>
          <input
            type="file"
            @change="handleFileChange"
            class="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100"
          />
        </div>

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeCreateModal">Cancel</Button>
          <Button type="submit" :loading="submitting">Submit Complaint</Button>
        </div>
      </form>
    </Modal>

    <!-- View/Edit Complaint Modal -->
    <Modal
      :is-open="showViewModal"
      :title="selectedComplaint ? selectedComplaint.title : 'Complaint Details'"
      size="lg"
      @close="closeViewModal"
    >
      <div v-if="selectedComplaint" class="space-y-4">
        <div>
          <label class="block text-sm font-semibold text-gray-700">Category</label>
          <Badge :variant="getCategoryVariant(selectedComplaint.category)" class="mt-1">
            {{ getCategoryDisplay(selectedComplaint.category) }}
          </Badge>
        </div>

        <div>
          <label class="block text-sm font-semibold text-gray-700">Status</label>
          <Badge :variant="getStatusVariant(selectedComplaint.status)" class="mt-1">
            {{ selectedComplaint.status_display || selectedComplaint.status }}
          </Badge>
        </div>

        <div>
          <label class="block text-sm font-semibold text-gray-700">Description</label>
          <p class="mt-1 text-sm text-gray-900 whitespace-pre-wrap">
            {{ selectedComplaint.description }}
          </p>
        </div>

        <div>
          <label class="block text-sm font-semibold text-gray-700">Filed By</label>
          <p class="mt-1 text-sm text-gray-900">{{ selectedComplaint.complainer_name }}</p>
        </div>

        <div>
          <label class="block text-sm font-semibold text-gray-700">Created</label>
          <p class="mt-1 text-sm text-gray-900">{{ formatDate(selectedComplaint.created_at) }}</p>
        </div>

        <div v-if="selectedComplaint.evidence">
          <label class="block text-sm font-semibold text-gray-700">Evidence</label>
          <a
            :href="selectedComplaint.evidence"
            target="_blank"
            class="mt-1 text-sm text-indigo-600 hover:text-indigo-900"
          >
            View Evidence File
          </a>
        </div>

        <div v-if="isStaff" class="pt-4 border-t">
          <label class="block text-sm font-semibold text-gray-700 mb-2">Update Status</label>
          <Select
            v-model="statusUpdateForm.status"
            :options="statusOptions.filter(opt => opt.value !== '')"
            placeholder="Select Status"
          />
          <div class="flex justify-end space-x-3 mt-4">
            <Button variant="secondary" @click="closeViewModal">Close</Button>
            <Button @click="updateComplaintStatus" :loading="updatingStatus">
              Update Status
            </Button>
          </div>
        </div>
      </div>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Textarea from '@/components/ui/Textarea.vue'
import Modal from '@/components/ui/Modal.vue'
import Badge from '@/components/ui/Badge.vue'
import StatsCard from '@/components/ui/StatsCard.vue'
import api from '@/services/api'
import {
  PlusIcon,
  ExclamationTriangleIcon,
  ClockIcon,
  ArrowPathIcon,
  CheckCircleIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'Complaints',
  components: {
    Card,
    Button,
    Input,
    Select,
    Textarea,
    Modal,
    Badge,
    StatsCard,
    PlusIcon,
    ExclamationTriangleIcon,
    ClockIcon,
    ArrowPathIcon,
    CheckCircleIcon
  },
  setup() {
    const authStore = useAuthStore()
    const complaints = ref([])
    const loading = ref(true)
    const showCreateModal = ref(false)
    const showViewModal = ref(false)
    const selectedComplaint = ref(null)
    const submitting = ref(false)
    const updatingStatus = ref(false)
    const evidenceFile = ref(null)

    const isStaff = computed(() => {
      return authStore.user?.is_staff || authStore.user?.is_superuser
    })

    const filters = reactive({
      category: '',
      status: '',
      search: ''
    })

    const formData = reactive({
      category: '',
      title: '',
      description: '',
      target_user: '',
      target_university: '',
      target_school: '',
      target_faculty: '',
      university: ''
    })

    const statusUpdateForm = reactive({
      status: ''
    })

    const errors = reactive({})

    const categoryOptions = [
      { value: '', label: 'All Categories' },
      { value: 'user', label: 'User (Student/Staff)' },
      { value: 'university', label: 'University' },
      { value: 'branch', label: 'Branch (School/College)' },
      { value: 'faculty', label: 'Faculty Member' }
    ]

    const statusOptions = [
      { value: '', label: 'All Statuses' },
      { value: 'pending', label: 'Pending' },
      { value: 'in_progress', label: 'In Progress' },
      { value: 'resolved', label: 'Resolved' },
      { value: 'dismissed', label: 'Dismissed' }
    ]

    const userOptions = ref([])
    const universityOptions = ref([])
    const schoolOptions = ref([])
    const facultyOptions = ref([])

    const filteredComplaints = computed(() => {
      let filtered = [...complaints.value]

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

    const totalComplaints = computed(() => complaints.value.length)
    const pendingComplaints = computed(() =>
      complaints.value.filter(c => c.status === 'pending').length
    )
    const inProgressComplaints = computed(() =>
      complaints.value.filter(c => c.status === 'in_progress').length
    )
    const resolvedComplaints = computed(() =>
      complaints.value.filter(c => c.status === 'resolved').length
    )

    const fetchComplaints = async () => {
      loading.value = true
      try {
        const params = new URLSearchParams()
        if (filters.category) params.append('category', filters.category)
        if (filters.status) params.append('status', filters.status)
        if (filters.search) params.append('search', filters.search)

        const response = await api.get(`/complaints/?${params.toString()}`)
        complaints.value = response.data.results || response.data || []
      } catch (error) {
        console.error('Error fetching complaints:', error)
      } finally {
        loading.value = false
      }
    }

    const fetchUniversities = async () => {
      try {
        const response = await api.get('/universities/')
        const universities = response.data.results || response.data || []
        universityOptions.value = universities.map(uni => ({
          value: uni.id,
          label: uni.name
        }))
      } catch (error) {
        console.error('Error fetching universities:', error)
      }
    }

    const fetchSchools = async () => {
      try {
        const response = await api.get('/academics/schools/')
        const schools = response.data.results || response.data || []
        schoolOptions.value = schools.map(school => ({
          value: school.id,
          label: school.name
        }))
      } catch (error) {
        console.error('Error fetching schools:', error)
      }
    }

    const fetchUsers = async () => {
      try {
        const response = await api.get('/users/')
        const users = response.data.results || response.data || []
        userOptions.value = users.map(user => ({
          value: user.id,
          label: `${user.first_name} ${user.last_name} (${user.email})`
        }))
      } catch (error) {
        console.error('Error fetching users:', error)
      }
    }

    const fetchFaculty = async () => {
      try {
        const response = await api.get('/academics/faculty/')
        const faculty = response.data.results || response.data || []
        facultyOptions.value = faculty.map(f => ({
          value: f.id,
          label: f.full_name || `${f.user?.first_name} ${f.user?.last_name}`
        }))
      } catch (error) {
        console.error('Error fetching faculty:', error)
      }
    }

    const applyFilters = () => {
      fetchComplaints()
    }

    const clearFilters = () => {
      filters.category = ''
      filters.status = ''
      filters.search = ''
      fetchComplaints()
    }

    const handleFileChange = event => {
      evidenceFile.value = event.target.files[0]
    }

    const handleCreateComplaint = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        // Get university from active account
        const universityId =
          authStore.user?.active_account?.university?.id ||
          localStorage.getItem('selected_university_id')

        const formDataToSend = new FormData()
        formDataToSend.append('category', formData.category)
        formDataToSend.append('title', formData.title)
        formDataToSend.append('description', formData.description)
        if (universityId) formDataToSend.append('university', universityId)

        // Add target based on category
        if (formData.category === 'user' && formData.target_user) {
          formDataToSend.append('target_user', formData.target_user)
        } else if (formData.category === 'university' && formData.target_university) {
          formDataToSend.append('target_university', formData.target_university)
        } else if (formData.category === 'branch' && formData.target_school) {
          formDataToSend.append('target_school', formData.target_school)
        } else if (formData.category === 'faculty' && formData.target_faculty) {
          formDataToSend.append('target_faculty', formData.target_faculty)
        }

        if (evidenceFile.value) {
          formDataToSend.append('evidence', evidenceFile.value)
        }

        const response = await api.post('/complaints/', formDataToSend, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })

        if (response.status === 201) {
          closeCreateModal()
          fetchComplaints()
        }
      } catch (error) {
        if (error.response?.data) {
          Object.assign(errors, error.response.data)
        }
      } finally {
        submitting.value = false
      }
    }

    const viewComplaint = complaint => {
      selectedComplaint.value = complaint
      statusUpdateForm.status = complaint.status
      showViewModal.value = true
    }

    const updateComplaintStatus = async () => {
      if (!selectedComplaint.value) return

      updatingStatus.value = true
      try {
        const response = await api.patch(`/complaints/${selectedComplaint.value.id}/`, {
          status: statusUpdateForm.status
        })

        if (response.status === 200) {
          selectedComplaint.value.status = statusUpdateForm.status
          selectedComplaint.value.status_display = statusOptions.find(
            opt => opt.value === statusUpdateForm.status
          )?.label
          fetchComplaints()
        }
      } catch (error) {
        console.error('Error updating complaint status:', error)
      } finally {
        updatingStatus.value = false
      }
    }

    const closeCreateModal = () => {
      showCreateModal.value = false
      Object.keys(formData).forEach(key => {
        formData[key] = ''
      })
      evidenceFile.value = null
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const closeViewModal = () => {
      showViewModal.value = false
      selectedComplaint.value = null
      statusUpdateForm.status = ''
    }

    const getCategoryVariant = category => {
      const variants = {
        user: 'warning',
        university: 'error',
        branch: 'info',
        faculty: 'primary'
      }
      return variants[category] || 'default'
    }

    const getCategoryDisplay = category => {
      const option = categoryOptions.find(opt => opt.value === category)
      return option ? option.label : category
    }

    const getStatusVariant = status => {
      const variants = {
        pending: 'warning',
        in_progress: 'info',
        resolved: 'success',
        dismissed: 'default'
      }
      return variants[status] || 'default'
    }

    const formatDate = dateString => {
      if (!dateString) return 'N/A'
      const date = new Date(dateString)
      return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { timeStyle: 'short' })
    }

    onMounted(() => {
      fetchComplaints()
      fetchUniversities()
      fetchSchools()
      fetchUsers()
      fetchFaculty()
    })

    return {
      complaints,
      loading,
      showCreateModal,
      showViewModal,
      selectedComplaint,
      submitting,
      updatingStatus,
      isStaff,
      filters,
      formData,
      statusUpdateForm,
      errors,
      categoryOptions,
      statusOptions,
      userOptions,
      universityOptions,
      schoolOptions,
      facultyOptions,
      filteredComplaints,
      totalComplaints,
      pendingComplaints,
      inProgressComplaints,
      resolvedComplaints,
      applyFilters,
      clearFilters,
      handleFileChange,
      handleCreateComplaint,
      viewComplaint,
      updateComplaintStatus,
      closeCreateModal,
      closeViewModal,
      getCategoryVariant,
      getCategoryDisplay,
      getStatusVariant,
      formatDate
    }
  }
}
</script>

