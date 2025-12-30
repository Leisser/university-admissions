<template>
  <div class="space-y-2">
    <label v-if="label" class="block text-sm font-medium text-gray-700">
      {{ label }}
      <span v-if="required" class="text-red-500 ml-1">*</span>
    </label>

    <div
      class="mt-1 flex justify-center px-6 pt-5 pb-6 border-2 border-gray-300 border-dashed rounded-md hover:border-gray-400 transition-colors"
    >
      <div class="space-y-1 text-center">
        <svg
          class="mx-auto h-12 w-12 text-gray-400"
          stroke="currentColor"
          fill="none"
          viewBox="0 0 48 48"
        >
          <path
            d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
        </svg>
        <div class="flex text-sm text-gray-600">
          <label
            :for="inputId"
            class="relative cursor-pointer bg-white rounded-md font-medium text-primary-600 hover:text-primary-500 focus-within:outline-none focus-within:ring-2 focus-within:ring-offset-2 focus-within:ring-primary-500"
          >
            <span>Upload a file</span>
            <input
              :id="inputId"
              ref="fileInput"
              type="file"
              :accept="accept"
              :multiple="multiple"
              :disabled="disabled"
              class="sr-only"
              @change="handleFileChange"
            />
          </label>
          <p class="pl-1">or drag and drop</p>
        </div>
        <p class="text-xs text-gray-500">
          {{ acceptText || 'PNG, JPG, PDF up to 10MB' }}
        </p>
      </div>
    </div>

    <!-- File List -->
    <div v-if="files.length > 0" class="mt-4">
      <h4 class="text-sm font-medium text-gray-900 mb-2">Selected Files:</h4>
      <div class="space-y-2">
        <div
          v-for="(file, index) in files"
          :key="index"
          class="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
        >
          <div class="flex items-center">
            <svg
              class="h-5 w-5 text-gray-400 mr-2"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
              />
            </svg>
            <div>
              <p class="text-sm font-medium text-gray-900">{{ file.name }}</p>
              <p class="text-xs text-gray-500">{{ formatFileSize(file.size) }}</p>
            </div>
          </div>
          <button type="button" class="text-red-600 hover:text-red-800" @click="removeFile(index)">
            <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M6 18L18 6M6 6l12 12"
              />
            </svg>
          </button>
        </div>
      </div>
    </div>

    <p v-if="error" class="text-red-500 text-sm mt-1">{{ error }}</p>
  </div>
</template>

<script>
import { ref, computed } from 'vue'

export default {
  name: 'FileUpload',
  props: {
    modelValue: {
      type: Array,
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
    acceptText: {
      type: String,
      default: ''
    },
    multiple: {
      type: Boolean,
      default: false
    },
    maxSize: {
      type: Number,
      default: 10 * 1024 * 1024 // 10MB
    },
    maxFiles: {
      type: Number,
      default: 5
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
    }
  },
  emits: ['update:modelValue', 'change'],
  setup(props, { emit }) {
    const files = ref([...props.modelValue])
    const fileInput = ref(null)

    const inputId = computed(() => `file-upload-${Math.random().toString(36).substr(2, 9)}`)

    const handleFileChange = event => {
      const selectedFiles = Array.from(event.target.files)

      // Validate file count
      if (props.multiple && files.value.length + selectedFiles.length > props.maxFiles) {
        emit('change', { error: `Maximum ${props.maxFiles} files allowed` })
        return
      }

      // Validate file sizes
      for (const file of selectedFiles) {
        if (file.size > props.maxSize) {
          emit('change', {
            error: `File ${file.name} is too large. Maximum size is ${formatFileSize(props.maxSize)}`
          })
          return
        }
      }

      if (props.multiple) {
        files.value.push(...selectedFiles)
      } else {
        files.value = selectedFiles
      }

      emit('update:modelValue', files.value)
      emit('change', { files: files.value })
    }

    const removeFile = index => {
      files.value.splice(index, 1)
      emit('update:modelValue', files.value)
      emit('change', { files: files.value })
    }

    const formatFileSize = bytes => {
      if (bytes === 0) return '0 Bytes'
      const k = 1024
      const sizes = ['Bytes', 'KB', 'MB', 'GB']
      const i = Math.floor(Math.log(bytes) / Math.log(k))
      return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
    }

    return {
      files,
      fileInput,
      inputId,
      handleFileChange,
      removeFile,
      formatFileSize
    }
  }
}
</script>
