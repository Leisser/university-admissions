<template>
  <StudentLayout>
    <div class="space-y-6">
      <!-- Header -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-gray-900">Resources</h1>
          <p class="text-gray-600">Access important documents, forms, and resources</p>
        </div>
        <div class="flex items-center space-x-3">
          <Button variant="outline" size="sm" @click="refreshResources">
            <ArrowPathIcon class="h-4 w-4 mr-2" />
            Refresh
          </Button>
        </div>
      </div>

      <!-- Resource Stats -->
      <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-primary-100 rounded-lg">
                <DocumentTextIcon class="h-6 w-6 text-primary-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Total Resources</p>
                <p class="text-2xl font-bold text-gray-900">{{ totalResources }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-success-100 rounded-lg">
                <CheckCircleIcon class="h-6 w-6 text-success-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Available</p>
                <p class="text-2xl font-bold text-gray-900">{{ availableResources }}</p>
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
                <p class="text-sm font-medium text-gray-600">Recently Updated</p>
                <p class="text-2xl font-bold text-gray-900">{{ recentResources }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-info-100 rounded-lg">
                <StarIcon class="h-6 w-6 text-info-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Favorites</p>
                <p class="text-2xl font-bold text-gray-900">{{ favoriteResources }}</p>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Filters -->
      <Card>
        <div class="p-6">
          <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div class="flex items-center space-x-4">
              <Select
                v-model="selectedCategory"
                label="Category"
                :options="categoryOptions"
                placeholder="All Categories"
                size="sm"
              />
              <Select
                v-model="selectedType"
                label="Type"
                :options="typeOptions"
                placeholder="All Types"
                size="sm"
              />
              <Input
                v-model="searchQuery"
                placeholder="Search resources..."
                size="sm"
              />
            </div>
            <div class="flex items-center space-x-2">
              <Button variant="secondary" size="sm" @click="clearFilters">
                Clear Filters
              </Button>
              <Button variant="primary" size="sm" @click="applyFilters">
                Apply Filters
              </Button>
            </div>
          </div>
        </div>
      </Card>

      <!-- Resources Grid -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <Card
          v-for="resource in filteredResources"
          :key="resource.id"
          class="hover:shadow-lg transition-shadow duration-200"
        >
          <div class="p-6">
            <div class="flex items-start justify-between mb-4">
              <div class="flex items-center space-x-3">
                <div :class="[
                  'h-10 w-10 rounded-lg flex items-center justify-center',
                  getResourceIconClass(resource.type)
                ]">
                  <component :is="getResourceIcon(resource.type)" class="h-5 w-5 text-white" />
                </div>
                <div>
                  <h3 class="text-lg font-semibold text-gray-900">{{ resource.title }}</h3>
                  <p class="text-sm text-gray-500">{{ resource.category }}</p>
                </div>
              </div>
              <button
                @click="toggleFavorite(resource)"
                class="p-1 text-gray-400 hover:text-yellow-500"
              >
                <StarIcon :class="[
                  'h-5 w-5',
                  resource.isFavorite ? 'text-yellow-500 fill-current' : ''
                ]" />
              </button>
            </div>

            <p class="text-gray-600 mb-4">{{ resource.description }}</p>

            <div class="flex items-center justify-between text-sm text-gray-500 mb-4">
              <span>{{ resource.fileSize }}</span>
              <span>{{ formatDate(resource.updatedAt) }}</span>
            </div>

            <div class="flex items-center justify-between">
              <div class="flex items-center space-x-2">
                <Badge :variant="getStatusVariant(resource.status)">
                  {{ resource.status }}
                </Badge>
                <Badge v-if="resource.isNew" variant="success">
                  New
                </Badge>
              </div>
              <div class="flex items-center space-x-2">
                <Button
                  size="sm"
                  variant="outline"
                  @click="previewResource(resource)"
                >
                  <EyeIcon class="h-4 w-4" />
                </Button>
                <Button
                  size="sm"
                  variant="primary"
                  @click="downloadResource(resource)"
                >
                  <ArrowDownTrayIcon class="h-4 w-4" />
                </Button>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Empty State -->
      <div v-if="filteredResources.length === 0" class="text-center py-12">
        <DocumentTextIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
        <h3 class="text-lg font-medium text-gray-900 mb-2">No resources found</h3>
        <p class="text-gray-500">No resources match your current filters.</p>
      </div>

      <!-- Resource Preview Modal -->
      <Modal
        :is-open="showPreviewModal"
        title="Resource Preview"
        size="lg"
        @close="showPreviewModal = false"
      >
        <div v-if="selectedResource" class="space-y-4">
          <div class="flex items-center space-x-4">
            <div :class="[
              'h-12 w-12 rounded-lg flex items-center justify-center',
              getResourceIconClass(selectedResource.type)
            ]">
              <component :is="getResourceIcon(selectedResource.type)" class="h-6 w-6 text-white" />
            </div>
            <div>
              <h3 class="text-lg font-semibold text-gray-900">{{ selectedResource.title }}</h3>
              <p class="text-sm text-gray-500">{{ selectedResource.category }}</p>
            </div>
          </div>

          <div>
            <h4 class="text-sm font-medium text-gray-600 mb-2">Description</h4>
            <p class="text-gray-900">{{ selectedResource.description }}</p>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <h4 class="text-sm font-medium text-gray-600 mb-2">File Size</h4>
              <p class="text-gray-900">{{ selectedResource.fileSize }}</p>
            </div>
            <div>
              <h4 class="text-sm font-medium text-gray-600 mb-2">Last Updated</h4>
              <p class="text-gray-900">{{ formatDateTime(selectedResource.updatedAt) }}</p>
            </div>
          </div>

          <div v-if="selectedResource.tags && selectedResource.tags.length > 0">
            <h4 class="text-sm font-medium text-gray-600 mb-2">Tags</h4>
            <div class="flex flex-wrap gap-2">
              <Badge
                v-for="tag in selectedResource.tags"
                :key="tag"
                variant="secondary"
              >
                {{ tag }}
              </Badge>
            </div>
          </div>

          <div class="flex justify-end space-x-3">
            <Button variant="secondary" @click="showPreviewModal = false">
              Close
            </Button>
            <Button variant="primary" @click="downloadResource(selectedResource)">
              <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
              Download
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  </StudentLayout>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useToast } from 'vue-toastification'
import {
  DocumentTextIcon,
  ArrowDownTrayIcon,
  EyeIcon,
  StarIcon,
  CheckCircleIcon,
  ClockIcon,
  ArrowPathIcon,
  AcademicCapIcon,
  ClipboardDocumentListIcon,
  CurrencyDollarIcon,
  UserGroupIcon,
  CogIcon
} from '@heroicons/vue/24/outline'

import StudentLayout from '@/layouts/StudentLayout.vue'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Badge from '@/components/ui/Badge.vue'
import Modal from '@/components/ui/Modal.vue'
import api from '@/services/api'

export default {
  name: 'Resources',
  components: {
    DocumentTextIcon,
    ArrowDownTrayIcon,
    EyeIcon,
    StarIcon,
    CheckCircleIcon,
    ClockIcon,
    ArrowPathIcon,
    AcademicCapIcon,
    ClipboardDocumentListIcon,
    CurrencyDollarIcon,
    UserGroupIcon,
    CogIcon,
    StudentLayout,
    Card,
    Button,
    Input,
    Select,
    Badge,
    Modal
  },
  setup() {
    const toast = useToast()

    // State
    const resources = ref([])
    const selectedResource = ref(null)
    const showPreviewModal = ref(false)
    const selectedCategory = ref('')
    const selectedType = ref('')
    const searchQuery = ref('')

    // Options
    const categoryOptions = [
      { value: '', label: 'All Categories' },
      { value: 'academic', label: 'Academic' },
      { value: 'administrative', label: 'Administrative' },
      { value: 'financial', label: 'Financial' },
      { value: 'student-life', label: 'Student Life' },
      { value: 'forms', label: 'Forms' },
      { value: 'policies', label: 'Policies' }
    ]

    const typeOptions = [
      { value: '', label: 'All Types' },
      { value: 'pdf', label: 'PDF' },
      { value: 'doc', label: 'Word Document' },
      { value: 'xls', label: 'Excel' },
      { value: 'ppt', label: 'PowerPoint' },
      { value: 'image', label: 'Image' },
      { value: 'video', label: 'Video' }
    ]

    // Computed
    const totalResources = computed(() => resources.value.length)
    const availableResources = computed(() => resources.value.filter(r => r.status === 'available').length)
    const recentResources = computed(() => {
      const oneWeekAgo = new Date()
      oneWeekAgo.setDate(oneWeekAgo.getDate() - 7)
      return resources.value.filter(r => new Date(r.updatedAt) >= oneWeekAgo).length
    })
    const favoriteResources = computed(() => resources.value.filter(r => r.isFavorite).length)

    const filteredResources = computed(() => {
      let filtered = [...resources.value]

      // Filter by category
      if (selectedCategory.value) {
        filtered = filtered.filter(r => r.category === selectedCategory.value)
      }

      // Filter by type
      if (selectedType.value) {
        filtered = filtered.filter(r => r.type === selectedType.value)
      }

      // Filter by search query
      if (searchQuery.value) {
        const query = searchQuery.value.toLowerCase()
        filtered = filtered.filter(r => 
          r.title.toLowerCase().includes(query) ||
          r.description.toLowerCase().includes(query) ||
          (r.tags && r.tags.some(tag => tag.toLowerCase().includes(query)))
        )
      }

      return filtered
    })

    // Methods
    const getResourceIcon = (type) => {
      const icons = {
        pdf: DocumentTextIcon,
        doc: DocumentTextIcon,
        xls: DocumentTextIcon,
        ppt: DocumentTextIcon,
        image: DocumentTextIcon,
        video: DocumentTextIcon,
        academic: AcademicCapIcon,
        administrative: ClipboardDocumentListIcon,
        financial: CurrencyDollarIcon,
        'student-life': UserGroupIcon,
        forms: ClipboardDocumentListIcon,
        policies: CogIcon
      }
      return icons[type] || DocumentTextIcon
    }

    const getResourceIconClass = (type) => {
      const classes = {
        pdf: 'bg-red-500',
        doc: 'bg-blue-500',
        xls: 'bg-green-500',
        ppt: 'bg-orange-500',
        image: 'bg-purple-500',
        video: 'bg-pink-500',
        academic: 'bg-primary-500',
        administrative: 'bg-gray-500',
        financial: 'bg-success-500',
        'student-life': 'bg-info-500',
        forms: 'bg-warning-500',
        policies: 'bg-gray-600'
      }
      return classes[type] || 'bg-gray-500'
    }

    const getStatusVariant = (status) => {
      const variants = {
        available: 'success',
        restricted: 'warning',
        unavailable: 'error'
      }
      return variants[status] || 'secondary'
    }

    const toggleFavorite = (resource) => {
      resource.isFavorite = !resource.isFavorite
      toast.success(resource.isFavorite ? 'Added to favorites' : 'Removed from favorites')
    }

    const previewResource = (resource) => {
      selectedResource.value = resource
      showPreviewModal.value = true
    }

    const downloadResource = (resource) => {
      toast.success(`Downloading ${resource.title}`)
      // Implement actual download logic
    }

    const refreshResources = () => {
      toast.info('Refreshing resources...')
      // Implement refresh logic
    }

    const clearFilters = () => {
      selectedCategory.value = ''
      selectedType.value = ''
      searchQuery.value = ''
    }

    const applyFilters = () => {
      // Filters are applied automatically through computed properties
      toast.info('Filters applied')
    }

    const formatDate = (date) => {
      return new Date(date).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric'
      })
    }

    const formatDateTime = (date) => {
      return new Date(date).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    const fetchResources = async () => {
      try {
        loading.value = true
        const response = await api.get('/resources/')
        resources.value = response.data.results || response.data || []
      } catch (error) {
        console.error('Failed to fetch resources:', error)
        toast.error('Failed to load resources')
      } finally {
        loading.value = false
      }
    }

    onMounted(() => {
      fetchResources()
    })

    return {
      resources,
      selectedResource,
      showPreviewModal,
      selectedCategory,
      selectedType,
      searchQuery,
      categoryOptions,
      typeOptions,
      totalResources,
      availableResources,
      recentResources,
      favoriteResources,
      filteredResources,
      getResourceIcon,
      getResourceIconClass,
      getStatusVariant,
      toggleFavorite,
      previewResource,
      downloadResource,
      refreshResources,
      clearFilters,
      applyFilters,
      formatDate,
      formatDateTime
    }
  }
}
</script>