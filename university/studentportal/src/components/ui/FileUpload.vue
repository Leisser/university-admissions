<template>
  <div class="w-full">
    <label
      v-if="label"
      :for="id"
      class="block text-sm font-medium text-gray-700 mb-2"
    >
      {{ label }}
      <span v-if="required" class="text-red-500">*</span>
    </label>
    
    <div
      :class="[
        'relative border-2 border-dashed rounded-lg p-6 transition-colors duration-200',
        {
          'border-primary-300 bg-primary-50': isDragOver,
          'border-gray-300 hover:border-gray-400': !isDragOver && !error,
          'border-red-300 bg-red-50': error,
          'border-gray-200 bg-gray-50': disabled
        }
      ]"
      @dragover.prevent="handleDragOver"
      @dragleave.prevent="handleDragLeave"
      @drop.prevent="handleDrop"
    >
      <input
        :id="id"
        ref="fileInput"
        type="file"
        :accept="accept"
        :multiple="multiple"
        :disabled="disabled"
        class="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
        @change="handleFileSelect"
      />
      
      <div class="text-center">
        <div class="mx-auto h-12 w-12 text-gray-400">
          <svg
            class="h-12 w-12"
            stroke="currentColor"
            fill="none"
            viewBox="0 0 48 48"
            aria-hidden="true"
          >
            <path
              d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
        </div>
        
        <div class="mt-4">
          <p class="text-sm text-gray-600">
            <span class="font-medium text-primary-600 hover:text-primary-500 cursor-pointer">
              Click to upload
            </span>
            or drag and drop
          </p>
          <p class="text-xs text-gray-500 mt-1">
            {{ acceptText || 'Any file type' }}
            <span v-if="maxSize">(Max {{ maxSize }})</span>
          </p>
        </div>
      </div>
    </div>
    
    <!-- File List -->
    <div v-if="files.length > 0" class="mt-4 space-y-2">
      <div
        v-for="(file, index) in files"
        :key="index"
        class="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
      >
        <div class="flex items-center space-x-3">
          <div class="flex-shrink-0">
            <div class="h-8 w-8 bg-primary-100 rounded-lg flex items-center justify-center">
              <svg class="h-4 w-4 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-sm font-medium text-gray-900 truncate">
              {{ file.name }}
            </p>
            <p class="text-xs text-gray-500">
              {{ formatFileSize(file.size) }}
            </p>
          </div>
        </div>
        <div class="flex items-center space-x-2">
          <button
            v-if="!disabled"
            @click="removeFile(index)"
            class="p-1 text-gray-400 hover:text-red-600 transition-colors duration-200"
          >
            <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
      </div>
    </div>
    
    <p v-if="error" class="mt-1 text-sm text-red-600">
      {{ error }}
    </p>
    
    <p v-else-if="helpText" class="mt-1 text-sm text-gray-500">
      {{ helpText }}
    </p>
  </div>
</template>

<script>
import { ref, computed } from 'vue'

export default {
  name: 'FileUpload',
  props: {
    modelValue: {
      type: [Array, File],
      default: () => []
    },
    label: {
      type: String,
      default: ''
    },
    accept: {
      type: String,
      default: ''
    },
    multiple: {
      type: Boolean,
      default: false
    },
    required: {
      type: Boolean,
      default: false
    },
    disabled: {
      type: Boolean,
      default: false
    },
    error: {
      type: String,
      default: ''
    },
    helpText: {
      type: String,
      default: ''
    },
    maxSize: {
      type: String,
      default: ''
    },
    maxFiles: {
      type: Number,
      default: null
    }
  },
  emits: ['update:modelValue', 'change'],
  setup(props, { emit }) {
    const fileInput = ref(null)
    const isDragOver = ref(false)
    const files = ref([])

    const id = computed(() => `file-upload-${Math.random().toString(36).substr(2, 9)}`)

    const acceptText = computed(() => {
      if (!props.accept) return ''
      const types = props.accept.split(',').map(type => type.trim())
      return types.join(', ')
    })

    const handleDragOver = (event) => {
      if (props.disabled) return
      event.preventDefault()
      isDragOver.value = true
    }

    const handleDragLeave = (event) => {
      if (props.disabled) return
      event.preventDefault()
      isDragOver.value = false
    }

    const handleDrop = (event) => {
      if (props.disabled) return
      event.preventDefault()
      isDragOver.value = false
      
      const droppedFiles = Array.from(event.dataTransfer.files)
      processFiles(droppedFiles)
    }

    const handleFileSelect = (event) => {
      const selectedFiles = Array.from(event.target.files)
      processFiles(selectedFiles)
    }

    const processFiles = (newFiles) => {
      if (props.maxFiles && files.value.length + newFiles.length > props.maxFiles) {
        alert(`Maximum ${props.maxFiles} files allowed`)
        return
      }

      const validFiles = newFiles.filter(file => {
        if (props.accept) {
          const acceptedTypes = props.accept.split(',').map(type => type.trim())
          const fileExtension = '.' + file.name.split('.').pop().toLowerCase()
          const mimeType = file.type.toLowerCase()
          
          const isAccepted = acceptedTypes.some(type => {
            if (type.startsWith('.')) {
              return fileExtension === type.toLowerCase()
            } else if (type.includes('/')) {
              return mimeType === type.toLowerCase()
            }
            return false
          })
          
          if (!isAccepted) {
            alert(`File type not allowed: ${file.name}`)
            return false
          }
        }

        if (props.maxSize) {
          const maxSizeBytes = parseFileSize(props.maxSize)
          if (file.size > maxSizeBytes) {
            alert(`File too large: ${file.name}`)
            return false
          }
        }

        return true
      })

      if (props.multiple) {
        files.value = [...files.value, ...validFiles]
        emit('update:modelValue', files.value)
      } else {
        files.value = validFiles.slice(0, 1)
        emit('update:modelValue', files.value[0] || null)
      }

      emit('change', files.value)
    }

    const removeFile = (index) => {
      files.value.splice(index, 1)
      if (props.multiple) {
        emit('update:modelValue', files.value)
      } else {
        emit('update:modelValue', files.value[0] || null)
      }
      emit('change', files.value)
    }

    const formatFileSize = (bytes) => {
      if (bytes === 0) return '0 Bytes'
      const k = 1024
      const sizes = ['Bytes', 'KB', 'MB', 'GB']
      const i = Math.floor(Math.log(bytes) / Math.log(k))
      return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
    }

    const parseFileSize = (size) => {
      const units = { B: 1, KB: 1024, MB: 1024 * 1024, GB: 1024 * 1024 * 1024 }
      const match = size.match(/^(\d+(?:\.\d+)?)\s*(B|KB|MB|GB)$/i)
      if (!match) return 0
      return parseFloat(match[1]) * units[match[2].toUpperCase()]
    }

    return {
      fileInput,
      isDragOver,
      files,
      id,
      acceptText,
      handleDragOver,
      handleDragLeave,
      handleDrop,
      handleFileSelect,
      removeFile,
      formatFileSize
    }
  }
}
</script>