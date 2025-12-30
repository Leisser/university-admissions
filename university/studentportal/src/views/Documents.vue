<template>
  <div class="space-y-6">
      <!-- Header -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-gray-900">Documents</h1>
          <p class="text-gray-600">Manage your application documents</p>
        </div>
        <Button @click="showUploadModal = true" variant="primary">
          <PlusIcon class="h-5 w-5 mr-2" />
          Upload Document
        </Button>
      </div>

      <!-- Document Categories -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card
          v-for="category in documentCategories"
          :key="category.id"
          class="hover:shadow-lg transition-shadow duration-200"
        >
          <div class="p-6">
            <div class="flex items-center justify-between mb-4">
              <div class="flex items-center">
                <div :class="['p-3 rounded-lg', category.color]">
                  <component :is="category.icon" class="h-6 w-6 text-white" />
                </div>
                <div class="ml-4">
                  <h3 class="text-lg font-semibold text-gray-900">{{ category.name }}</h3>
                  <p class="text-sm text-gray-600">{{ category.description }}</p>
                </div>
              </div>
              <Badge :variant="category.status === 'complete' ? 'success' : 'warning'">
                {{ category.count }}/{{ category.required }}
              </Badge>
            </div>
            
            <ProgressBar
              :value="(category.count / category.required) * 100"
              :max="100"
              :variant="category.status === 'complete' ? 'success' : 'primary'"
              size="sm"
            />
            
            <div class="mt-4">
              <Button
                size="sm"
                variant="outline"
                @click="viewCategoryDocuments(category.id)"
                class="w-full"
              >
                View Documents
              </Button>
            </div>
          </div>
        </Card>
      </div>

      <!-- Documents List -->
      <Card>
        <div class="card-header">
          <div class="flex items-center justify-between">
            <h3 class="text-lg font-semibold text-gray-900">All Documents</h3>
            <div class="flex items-center space-x-4">
              <Select
                v-model="filters.category"
                :options="categoryFilterOptions"
                placeholder="All Categories"
                size="sm"
              />
              <Select
                v-model="filters.status"
                :options="statusFilterOptions"
                placeholder="All Statuses"
                size="sm"
              />
            </div>
          </div>
        </div>
        <div class="card-body">
          <div v-if="loading" class="flex justify-center py-12">
            <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>

          <div v-else-if="filteredDocuments.length === 0" class="text-center py-12">
            <FolderIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 class="text-lg font-medium text-gray-900 mb-2">No documents found</h3>
            <p class="text-gray-500 mb-6">Upload your first document to get started.</p>
            <Button @click="showUploadModal = true" variant="primary">
              <PlusIcon class="h-5 w-5 mr-2" />
              Upload Document
            </Button>
          </div>

          <div v-else class="space-y-4">
            <div
              v-for="document in filteredDocuments"
              :key="document.id"
              class="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200"
            >
              <div class="flex items-center">
                <div class="p-3 bg-primary-100 rounded-lg">
                  <DocumentIcon class="h-6 w-6 text-primary-600" />
                </div>
                <div class="ml-4">
                  <h4 class="text-sm font-medium text-gray-900">{{ document.name }}</h4>
                  <p class="text-sm text-gray-500">{{ document.category }} • {{ formatFileSize(document.size) }}</p>
                  <p class="text-xs text-gray-400">Uploaded {{ formatDate(document.uploaded_at) }}</p>
                </div>
              </div>
              
              <div class="flex items-center space-x-3">
                <Badge :variant="getStatusVariant(document.status)">
                  {{ getStatusText(document.status) }}
                </Badge>
                
                <div class="flex items-center space-x-2">
                  <Button
                    size="sm"
                    variant="outline"
                    @click="downloadDocument(document)"
                  >
                    <ArrowDownTrayIcon class="h-4 w-4" />
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    @click="viewDocument(document)"
                  >
                    <EyeIcon class="h-4 w-4" />
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    @click="deleteDocument(document.id)"
                    class="text-error-600 hover:text-error-700"
                  >
                    <TrashIcon class="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </Card>

      <!-- Upload Modal -->
      <Modal
        :is-open="showUploadModal"
        title="Upload Document"
        @close="showUploadModal = false"
      >
        <div class="space-y-4">
          <Select
            v-model="uploadForm.category"
            label="Document Category"
            :options="categoryOptions"
            :error="uploadErrors.category"
            required
          />
          
          <Input
            v-model="uploadForm.name"
            label="Document Name"
            placeholder="Enter document name"
            :error="uploadErrors.name"
            required
          />
          
          <FileUpload
            v-model="uploadForm.files"
            label="Select File"
            accept=".pdf,.doc,.docx,.jpg,.jpeg,.png"
            accept-text="PDF, DOC, DOCX, JPG, PNG up to 10MB"
            :error="uploadErrors.files"
            required
            @upload="handleFileUpload"
          />
          
          <div class="flex justify-end space-x-3">
            <Button
              variant="secondary"
              @click="showUploadModal = false"
            >
              Cancel
            </Button>
            <Button
              variant="primary"
              :loading="uploading"
              :disabled="uploading"
              @click="submitUpload"
            >
              Upload Document
            </Button>
          </div>
        </div>
      </Modal>

      <!-- Document Viewer Modal -->
      <Modal
        :is-open="showViewerModal"
        title="Document Viewer"
        size="2xl"
        @close="showViewerModal = false"
      >
        <div v-if="selectedDocument" class="space-y-4">
          <div class="flex items-center justify-between">
            <div>
              <h3 class="text-lg font-semibold text-gray-900">{{ selectedDocument.name }}</h3>
              <p class="text-sm text-gray-600">{{ selectedDocument.category }}</p>
            </div>
            <Badge :variant="getStatusVariant(selectedDocument.status)">
              {{ getStatusText(selectedDocument.status) }}
            </Badge>
          </div>
          
          <div class="border border-gray-200 rounded-lg p-4 bg-gray-50">
            <div class="text-center">
              <DocumentIcon class="h-16 w-16 text-gray-400 mx-auto mb-4" />
              <p class="text-gray-600">Document preview not available</p>
              <p class="text-sm text-gray-500 mt-2">{{ formatFileSize(selectedDocument.size) }}</p>
            </div>
          </div>
          
          <div class="flex justify-end space-x-3">
            <Button
              variant="secondary"
              @click="downloadDocument(selectedDocument)"
            >
              <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
              Download
            </Button>
            <Button
              variant="primary"
              @click="showViewerModal = false"
            >
              Close
            </Button>
          </div>
        </div>
      </Modal>
    </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useToast } from 'vue-toastification'
import {
  PlusIcon,
  FolderIcon,
  DocumentIcon,
  ArrowDownTrayIcon,
  EyeIcon,
  TrashIcon,
  AcademicCapIcon,
  IdentificationIcon,
  PhotoIcon,
  DocumentTextIcon
} from '@heroicons/vue/24/outline'

import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Badge from '@/components/ui/Badge.vue'
import ProgressBar from '@/components/ui/ProgressBar.vue'
import Modal from '@/components/ui/Modal.vue'
import FileUpload from '@/components/ui/FileUpload.vue'
import { documentsAPI } from '@/services/api'

export default {
  name: 'Documents',
  components: {
    PlusIcon,
    FolderIcon,
    DocumentIcon,
    ArrowDownTrayIcon,
    EyeIcon,
    TrashIcon,
    AcademicCapIcon,
    IdentificationIcon,
    PhotoIcon,
    DocumentTextIcon,
    Card,
    Button,
    Input,
    Select,
    Badge,
    ProgressBar,
    Modal,
    FileUpload
  },
  setup() {
    const toast = useToast()

    // State
    const documents = ref([])
    const loading = ref(true)
    const uploading = ref(false)
    const showUploadModal = ref(false)
    const showViewerModal = ref(false)
    const selectedDocument = ref(null)

    // Filters
    const filters = reactive({
      category: '',
      status: ''
    })

    // Upload form
    const uploadForm = reactive({
      category: '',
      name: '',
      files: []
    })

    const uploadErrors = reactive({})

    // Document categories
    const documentCategories = ref([
      {
        id: 'academic',
        name: 'Academic Records',
        description: 'Transcripts, certificates, diplomas',
        icon: AcademicCapIcon,
        color: 'bg-primary-600',
        count: 2,
        required: 3,
        status: 'incomplete'
      },
      {
        id: 'identity',
        name: 'Identity Documents',
        description: 'National ID, passport, birth certificate',
        icon: IdentificationIcon,
        color: 'bg-success-600',
        count: 2,
        required: 2,
        status: 'complete'
      },
      {
        id: 'photos',
        name: 'Photos',
        description: 'Passport photos, profile pictures',
        icon: PhotoIcon,
        color: 'bg-warning-600',
        count: 1,
        required: 2,
        status: 'incomplete'
      }
    ])

    // Options
    const categoryOptions = [
      { value: 'academic', label: 'Academic Records' },
      { value: 'identity', label: 'Identity Documents' },
      { value: 'photos', label: 'Photos' },
      { value: 'other', label: 'Other' }
    ]

    const categoryFilterOptions = [
      { value: '', label: 'All Categories' },
      ...categoryOptions
    ]

    const statusFilterOptions = [
      { value: '', label: 'All Statuses' },
      { value: 'uploaded', label: 'Uploaded' },
      { value: 'verified', label: 'Verified' },
      { value: 'rejected', label: 'Rejected' }
    ]

    // Computed
    const filteredDocuments = computed(() => {
      let filtered = documents.value

      if (filters.category) {
        filtered = filtered.filter(doc => doc.category === filters.category)
      }

      if (filters.status) {
        filtered = filtered.filter(doc => doc.status === filters.status)
      }

      return filtered
    })

    // Methods
    const fetchDocuments = async () => {
      loading.value = true
      try {
        const response = await documentsAPI.getAll()
        documents.value = response.data.results || response.data

        // If no documents from API, use dummy data
        if (!documents.value || documents.value.length === 0) {
          documents.value = [
            {
              id: '1',
              name: 'High School Transcript.pdf',
              category: 'academic',
              status: 'verified',
              size: 2457600,
              uploadedAt: '2024-10-15T10:30:00Z',
              type: 'application/pdf'
            },
            {
              id: '2',
              name: 'High School Certificate.pdf',
              category: 'academic',
              status: 'verified',
              size: 1843200,
              uploadedAt: '2024-10-15T10:35:00Z',
              type: 'application/pdf'
            },
            {
              id: '3',
              name: 'National ID Card.pdf',
              category: 'identity',
              status: 'verified',
              size: 1024000,
              uploadedAt: '2024-10-16T09:15:00Z',
              type: 'application/pdf'
            },
            {
              id: '4',
              name: 'Passport Copy.pdf',
              category: 'identity',
              status: 'verified',
              size: 1536000,
              uploadedAt: '2024-10-16T09:20:00Z',
              type: 'application/pdf'
            },
            {
              id: '5',
              name: 'Passport Photo.jpg',
              category: 'photos',
              status: 'uploaded',
              size: 512000,
              uploadedAt: '2024-10-17T14:45:00Z',
              type: 'image/jpeg'
            },
            {
              id: '6',
              name: 'Recommendation Letter - Prof. Smith.pdf',
              category: 'other',
              status: 'uploaded',
              size: 2048000,
              uploadedAt: '2024-10-18T11:00:00Z',
              type: 'application/pdf'
            },
            {
              id: '7',
              name: 'Personal Statement.pdf',
              category: 'other',
              status: 'verified',
              size: 1228800,
              uploadedAt: '2024-10-18T11:30:00Z',
              type: 'application/pdf'
            },
            {
              id: '8',
              name: 'Birth Certificate.pdf',
              category: 'identity',
              status: 'rejected',
              size: 921600,
              uploadedAt: '2024-10-19T08:00:00Z',
              type: 'application/pdf'
            }
          ]
        }
      } catch (error) {
        console.error('Failed to fetch documents:', error)
        // Use dummy data on error
        documents.value = [
          {
            id: '1',
            name: 'High School Transcript.pdf',
            category: 'academic',
            status: 'verified',
            size: 2457600,
            uploadedAt: '2024-10-15T10:30:00Z',
            type: 'application/pdf'
          },
          {
            id: '2',
            name: 'High School Certificate.pdf',
            category: 'academic',
            status: 'verified',
            size: 1843200,
            uploadedAt: '2024-10-15T10:35:00Z',
            type: 'application/pdf'
          },
          {
            id: '3',
            name: 'National ID Card.pdf',
            category: 'identity',
            status: 'verified',
            size: 1024000,
            uploadedAt: '2024-10-16T09:15:00Z',
            type: 'application/pdf'
          },
          {
            id: '4',
            name: 'Passport Copy.pdf',
            category: 'identity',
            status: 'verified',
            size: 1536000,
            uploadedAt: '2024-10-16T09:20:00Z',
            type: 'application/pdf'
          },
          {
            id: '5',
            name: 'Passport Photo.jpg',
            category: 'photos',
            status: 'uploaded',
            size: 512000,
            uploadedAt: '2024-10-17T14:45:00Z',
            type: 'image/jpeg'
          },
          {
            id: '6',
            name: 'Recommendation Letter - Prof. Smith.pdf',
            category: 'other',
            status: 'uploaded',
            size: 2048000,
            uploadedAt: '2024-10-18T11:00:00Z',
            type: 'application/pdf'
          },
          {
            id: '7',
            name: 'Personal Statement.pdf',
            category: 'other',
            status: 'verified',
            size: 1228800,
            uploadedAt: '2024-10-18T11:30:00Z',
            type: 'application/pdf'
          },
          {
            id: '8',
            name: 'Birth Certificate.pdf',
            category: 'identity',
            status: 'rejected',
            size: 921600,
            uploadedAt: '2024-10-19T08:00:00Z',
            type: 'application/pdf'
          }
        ]
      } finally {
        loading.value = false
      }
    }

    const handleFileUpload = async ({ file, formData, index }) => {
      try {
        const response = await documentsAPI.upload(formData)
        toast.success('Document uploaded successfully!')
        fetchDocuments()
      } catch (error) {
        console.error('Upload failed:', error)
        toast.error('Failed to upload document')
      }
    }

    const submitUpload = () => {
      // Validate form
      clearUploadErrors()
      let isValid = true

      if (!uploadForm.category) {
        uploadErrors.category = 'Category is required'
        isValid = false
      }

      if (!uploadForm.name) {
        uploadErrors.name = 'Document name is required'
        isValid = false
      }

      if (uploadForm.files.length === 0) {
        uploadErrors.files = 'Please select a file'
        isValid = false
      }

      if (!isValid) return

      // Upload files
      uploading.value = true
      uploadForm.files.forEach(file => {
        const formData = new FormData()
        formData.append('file', file)
        formData.append('category', uploadForm.category)
        formData.append('name', uploadForm.name)
        
        handleFileUpload({ file, formData, index: 0 })
      })

      // Reset form
      uploadForm.category = ''
      uploadForm.name = ''
      uploadForm.files = []
      showUploadModal.value = false
      uploading.value = false
    }

    const downloadDocument = async (document) => {
      try {
        const response = await documentsAPI.download(document.id)
        // Handle file download
        const blob = new Blob([response.data])
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = document.name
        link.click()
        window.URL.revokeObjectURL(url)
        toast.success(`Downloading ${document.name}`)
      } catch (error) {
        console.error('Failed to download document:', error)
        toast.error('Failed to download document')
      }
    }

    const viewDocument = (document) => {
      selectedDocument.value = document
      showViewerModal.value = true
    }

    const deleteDocument = async (documentId) => {
      if (confirm('Are you sure you want to delete this document?')) {
        try {
          await documentsAPI.delete(documentId)
          toast.success('Document deleted successfully!')
          fetchDocuments()
        } catch (error) {
          toast.error('Failed to delete document')
        }
      }
    }

    const viewCategoryDocuments = (categoryId) => {
      filters.category = categoryId
    }

    const getStatusVariant = (status) => {
      const variants = {
        uploaded: 'info',
        verified: 'success',
        rejected: 'error'
      }
      return variants[status] || 'default'
    }

    const getStatusText = (status) => {
      const texts = {
        uploaded: 'Uploaded',
        verified: 'Verified',
        rejected: 'Rejected'
      }
      return texts[status] || status
    }

    const formatFileSize = (bytes) => {
      if (bytes === 0) return '0 Bytes'
      const k = 1024
      const sizes = ['Bytes', 'KB', 'MB', 'GB']
      const i = Math.floor(Math.log(bytes) / Math.log(k))
      return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
    }

    const formatDate = (date) => {
      return new Date(date).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric'
      })
    }

    const clearUploadErrors = () => {
      Object.keys(uploadErrors).forEach(key => delete uploadErrors[key])
    }

    onMounted(() => {
      fetchDocuments()
    })

    return {
      documents,
      loading,
      uploading,
      showUploadModal,
      showViewerModal,
      selectedDocument,
      filters,
      uploadForm,
      uploadErrors,
      documentCategories,
      categoryOptions,
      categoryFilterOptions,
      statusFilterOptions,
      filteredDocuments,
      handleFileUpload,
      submitUpload,
      downloadDocument,
      viewDocument,
      deleteDocument,
      viewCategoryDocuments,
      getStatusVariant,
      getStatusText,
      formatFileSize,
      formatDate
    }
  }
}
</script>
