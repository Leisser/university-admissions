<template>
  <div class="space-y-6">
    <!-- Success Message -->
    <div v-if="successMessage" class="bg-green-50 border border-green-200 rounded-md p-4">
      <div class="flex">
        <div class="flex-shrink-0">
          <svg class="h-5 w-5 text-green-400" viewBox="0 0 20 20" fill="currentColor">
            <path
              fill-rule="evenodd"
              d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
              clip-rule="evenodd"
            />
          </svg>
        </div>
        <div class="ml-3">
          <p class="text-sm font-medium text-green-800">
            {{ successMessage }}
          </p>
        </div>
      </div>
    </div>

    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Academic Schools</h1>
        <p class="text-gray-600">Manage academic schools and faculties</p>
      </div>
      <div class="flex space-x-3">
        <Button variant="secondary" @click="refetchSchools" :loading="loading"> Refresh </Button>
        <Button @click="showCreateModal = true"> Create School </Button>
      </div>
    </div>

    <!-- Schools Table -->
    <Card>
      <DataTable :columns="columns" :data="schools" :loading="loading" :actions="actions" />
    </Card>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingSchool"
      :title="editingSchool ? 'Edit School' : 'Create School'"
      size="md"
      @close="closeModal"
    >
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <Input
          v-model="formData.name"
          label="School Name"
          placeholder="e.g., School of Engineering"
          :error="errors.name"
          required
        />

        <Input
          v-model="formData.code"
          label="School Code"
          placeholder="e.g., ENG"
          :error="errors.code"
          required
        />

        <Textarea
          v-model="formData.description"
          label="Description"
          placeholder="Enter school description..."
          :error="errors.description"
          rows="4"
        />

        <div class="flex justify-end space-x-3 pt-4">
          <Button type="button" variant="outline" @click="closeModal"> Cancel </Button>
          <Button type="submit" :loading="submitting">
            {{ editingSchool ? 'Update School' : 'Create School' }}
          </Button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, computed, watch } from 'vue'
import { useQuery, useMutation } from '@vue/apollo-composable'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Textarea from '@/components/ui/Textarea.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import { GET_ALL_SCHOOLS } from '@/graphql/queries'
import { CREATE_SCHOOL, UPDATE_SCHOOL, DELETE_SCHOOL } from '@/graphql/mutations'

export default {
  name: 'Schools',
  components: {
    Card,
    Button,
    Input,
    Textarea,
    Modal,
    DataTable
  },
  setup() {
    const showCreateModal = ref(false)
    const editingSchool = ref(null)
    const submitting = ref(false)
    const successMessage = ref('')

    // GraphQL Query
    const { result, loading, error, refetch: refetchSchools } = useQuery(GET_ALL_SCHOOLS)

    // GraphQL Mutations
    const { mutate: createSchool } = useMutation(CREATE_SCHOOL)
    const { mutate: updateSchool } = useMutation(UPDATE_SCHOOL)
    const { mutate: deleteSchool } = useMutation(DELETE_SCHOOL)

    const schools = computed(() => result.value?.allSchools || [])

    // Error handling
    watch(error, (err) => {
      if (err) {
        console.error('GraphQL Error:', err)
      }
    })

    const formData = reactive({
      name: '',
      code: '',
      description: ''
    })

    const errors = reactive({})

    const columns = [
      {
        key: 'code',
        header: 'Code',
        render: (value) => `<span class="font-mono font-semibold text-gray-900">${value}</span>`
      },
      {
        key: 'name',
        header: 'School Name',
        render: (value, row) => `
          <div class="flex items-center">
            <div class="w-10 h-10 bg-indigo-100 rounded-lg flex items-center justify-center mr-3">
              <span class="text-indigo-600 text-sm font-bold">${value.charAt(0)}</span>
            </div>
            <div>
              <div class="font-medium text-gray-900">${value}</div>
              <div class="text-sm text-gray-500">${row.code}</div>
            </div>
          </div>
        `
      },
      {
        key: 'description',
        header: 'Description',
        render: (value) => value || '<span class="text-gray-400">No description</span>'
      }
    ]

    const actions = (school) => `
      <div class="flex space-x-2">
        <button
          onclick="editSchool('${school.id}')"
          class="text-indigo-600 hover:text-indigo-900 font-medium"
        >
          Edit
        </button>
        <button
          onclick="deleteSchoolAction('${school.id}')"
          class="text-red-600 hover:text-red-900 font-medium"
        >
          Delete
        </button>
      </div>
    `

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      // Basic validation
      if (!formData.name) {
        errors.name = 'School name is required'
        submitting.value = false
        return
      }
      if (!formData.code) {
        errors.code = 'School code is required'
        submitting.value = false
        return
      }

      try {
        if (editingSchool.value) {
          // Update existing school
          await updateSchool({
            id: editingSchool.value.id,
            name: formData.name,
            code: formData.code,
            description: formData.description || ''
          })
          successMessage.value = 'School updated successfully!'
        } else {
          // Create new school
          await createSchool({
            name: formData.name,
            code: formData.code,
            description: formData.description || ''
          })
          successMessage.value = 'School created successfully!'
        }

        closeModal()
        await refetchSchools()

        // Clear success message after 3 seconds
        setTimeout(() => {
          successMessage.value = ''
        }, 3000)
      } catch (error) {
        console.error('Error submitting school:', error)
        if (error.graphQLErrors?.length > 0) {
          const gqlError = error.graphQLErrors[0]
          errors.general = gqlError.message
        } else {
          errors.general = 'An error occurred while saving the school'
        }
      } finally {
        submitting.value = false
      }
    }

    const closeModal = () => {
      showCreateModal.value = false
      editingSchool.value = null
      Object.keys(formData).forEach(key => {
        formData[key] = ''
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editSchool = (id) => {
      const school = schools.value.find(s => s.id === id)
      if (school) {
        editingSchool.value = school
        Object.assign(formData, {
          name: school.name,
          code: school.code,
          description: school.description || ''
        })
        showCreateModal.value = true
      }
    }

    const deleteSchoolAction = async (id) => {
      if (confirm('Are you sure you want to delete this school? This action cannot be undone.')) {
        try {
          await deleteSchool({ id })
          successMessage.value = 'School deleted successfully!'
          await refetchSchools()

          setTimeout(() => {
            successMessage.value = ''
          }, 3000)
        } catch (error) {
          console.error('Error deleting school:', error)
          alert('Failed to delete school. It may have associated departments.')
        }
      }
    }

    // Make functions available globally for inline onclick handlers
    window.editSchool = editSchool
    window.deleteSchoolAction = deleteSchoolAction

    return {
      schools,
      loading,
      showCreateModal,
      editingSchool,
      submitting,
      formData,
      errors,
      columns,
      actions,
      successMessage,
      refetchSchools,
      handleSubmit,
      closeModal,
      editSchool,
      deleteSchoolAction
    }
  }
}
</script>

