<template>
  <div class="space-y-6">
    <!-- Page Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">University Management</h1>
        <p class="text-gray-600">Manage universities and their configurations</p>
      </div>
      <Button @click="showCreateModal = true"> Create University </Button>
    </div>

    <!-- Universities Table -->
    <Card>
      <DataTable :columns="columns" :data="universities" :loading="loading" :actions="actions" />
    </Card>

    <!-- Create/Edit Modal -->
    <Modal
      :is-open="showCreateModal || !!editingUniversity"
      :title="editingUniversity ? 'Edit University' : 'Create University'"
      size="lg"
      @close="closeModal"
    >
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            v-model="formData.name"
            label="University Branch Name"
            placeholder="Enter university name"
            :error="errors.name"
            required
          />

          <Input
            v-model="formData.code"
            label="University Branch Code"
            placeholder="Enter university code"
            :error="errors.code"
            required
          />

          <Input
            v-model="formData.domain"
            label="Domain"
            placeholder="Enter domain"
            :error="errors.domain"
            required
          />

          <Input
            v-model="formData.phone"
            type="tel"
            label="Phone"
            placeholder="Enter phone number"
            :error="errors.phone"
          />

          <Input
            v-model="formData.email"
            type="email"
            label="Email"
            placeholder="Enter email address"
            :error="errors.email"
            required
          />

          <Input
            v-model="formData.website"
            type="url"
            label="Website"
            placeholder="Enter website URL"
            :error="errors.website"
          />
        </div>

        <Textarea
          v-model="formData.address"
          label="Address"
          placeholder="Enter university address"
          :error="errors.address"
          required
        />

        <div class="flex items-center">
          <input
            v-model="formData.is_active"
            type="checkbox"
            id="is_active"
            class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label for="is_active" class="ml-2 block text-sm text-gray-900"> Active </label>
        </div>

        <div class="flex justify-end space-x-3 pt-4">
          <Button variant="secondary" @click="closeModal"> Cancel </Button>
          <Button type="submit" :loading="submitting">
            {{ editingUniversity ? 'Update' : 'Create' }} University
          </Button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Textarea from '@/components/ui/Textarea.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import api from '@/services/api'

export default {
  name: 'Universities',
  components: {
    Card,
    Button,
    Input,
    Textarea,
    Modal,
    DataTable
  },
  setup() {
    const universities = ref([])
    const loading = ref(true)
    const showCreateModal = ref(false)
    const editingUniversity = ref(null)
    const submitting = ref(false)

    const formData = reactive({
      name: '',
      code: '',
      domain: '',
      address: '',
      phone: '',
      email: '',
      website: '',
      is_active: true
    })

    const errors = reactive({})

    const columns = [
      {
        key: 'name',
        header: 'University Branch Name',
        render: (value, row) => `
          <div class="flex items-center">
            <div class="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center mr-3">
              <span class="text-primary-600 text-sm font-medium">${value.charAt(0)}</span>
            </div>
            <div>
              <div class="font-medium text-gray-900">${value}</div>
              <div class="text-sm text-gray-500">${row.code}</div>
            </div>
          </div>
        `
      },
      {
        key: 'domain',
        header: 'Domain'
      },
      {
        key: 'is_active',
        header: 'Status',
        render: value => `
          <span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
            value ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
          }">
            ${value ? 'Active' : 'Inactive'}
          </span>
        `
      },
      {
        key: 'created_at',
        header: 'Created',
        render: value => new Date(value).toLocaleDateString()
      }
    ]

    const actions = university => `
      <div class="flex space-x-2">
        <button
          onclick="editUniversity('${university.id}')"
          class="text-primary-600 hover:text-primary-900"
        >
          Edit
        </button>
        <button
          onclick="deleteUniversity('${university.id}')"
          class="text-red-600 hover:text-red-900"
        >
          Delete
        </button>
      </div>
    `

    const fetchUniversities = async () => {
      loading.value = true
      try {
        const response = await api.get('/universities/')
        universities.value = response.data.results || response.data
      } catch (error) {
        console.error('Error fetching universities:', error)
      } finally {
        loading.value = false
      }
    }

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      try {
        const url = editingUniversity.value
          ? `/universities/${editingUniversity.value.id}/`
          : '/universities/'
        const method = editingUniversity.value ? 'PUT' : 'POST'

        const response = await api({
          method,
          url,
          data: formData
        })

        if (response.status === 200 || response.status === 201) {
          closeModal()
          fetchUniversities()
        }
      } catch (error) {
        if (error.response?.data) {
          Object.assign(errors, error.response.data)
        }
      } finally {
        submitting.value = false
      }
    }

    const closeModal = () => {
      showCreateModal.value = false
      editingUniversity.value = null
      Object.keys(formData).forEach(key => {
        if (key === 'is_active') {
          formData[key] = true
        } else {
          formData[key] = ''
        }
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editUniversity = id => {
      const university = universities.value.find(u => u.id === id)
      if (university) {
        editingUniversity.value = university
        Object.assign(formData, university)
        showCreateModal.value = true
      }
    }

    const deleteUniversity = async id => {
      if (confirm('Are you sure you want to delete this university?')) {
        try {
          await api.delete(`/universities/${id}/`)
          fetchUniversities()
        } catch (error) {
          console.error('Error deleting university:', error)
        }
      }
    }

    // Make functions available globally for inline onclick handlers
    window.editUniversity = editUniversity
    window.deleteUniversity = deleteUniversity

    onMounted(() => {
      fetchUniversities()
    })

    return {
      universities,
      loading,
      showCreateModal,
      editingUniversity,
      submitting,
      formData,
      errors,
      columns,
      actions,
      handleSubmit,
      closeModal
    }
  }
}
</script>
