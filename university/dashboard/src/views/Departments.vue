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
        <h1 class="text-2xl font-bold text-gray-900">Departments</h1>
        <p class="text-gray-600">Manage academic departments</p>
      </div>
      <div class="flex space-x-3">
        <Button variant="secondary" @click="refetchDepartments" :loading="loading">Refresh</Button>
        <Button @click="showCreateModal = true">Create Department</Button>
      </div>
    </div>

    <!-- Departments Table -->
    <Card>
      <DataTable :columns="columns" :data="departments" :loading="loading" :actions="actions" />
    </Card>

    <!-- Create/Edit Modal -->
    <Modal :is-open="showCreateModal || !!editingDepartment" :title="editingDepartment ? 'Edit Department' : 'Create Department'" size="md" @close="closeModal">
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <Select v-model="formData.schoolId" label="School" :options="schoolOptions" :error="errors.schoolId" required />
        <Input v-model="formData.name" label="Department Name" placeholder="e.g., Computer Science" :error="errors.name" required />
        <Input v-model="formData.code" label="Department Code" placeholder="e.g., CS" :error="errors.code" required />
        <Input v-model="formData.email" label="Email" type="email" placeholder="dept@university.edu" :error="errors.email" />
        <Input v-model="formData.phone" label="Phone" placeholder="+256 XXX XXX XXX" :error="errors.phone" />
        <Input v-model="formData.website" label="Website" placeholder="https://..." :error="errors.website" />
        <div class="grid grid-cols-2 gap-4">
          <Input v-model="formData.building" label="Building" placeholder="Building name" :error="errors.building" />
          <Input v-model="formData.officeNumber" label="Office Number" placeholder="Room 101" :error="errors.officeNumber" />
        </div>
        <Textarea v-model="formData.description" label="Description" placeholder="Enter department description..." :error="errors.description" rows="3" />
        <div class="flex justify-end space-x-3 pt-4">
          <Button type="button" variant="outline" @click="closeModal">Cancel</Button>
          <Button type="submit" :loading="submitting">{{ editingDepartment ? 'Update Department' : 'Create Department' }}</Button>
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
import Select from '@/components/ui/Select.vue'
import Textarea from '@/components/ui/Textarea.vue'
import Modal from '@/components/ui/Modal.vue'
import DataTable from '@/components/ui/DataTable.vue'
import { GET_ALL_DEPARTMENTS, GET_ALL_SCHOOLS } from '@/graphql/queries'
import { CREATE_DEPARTMENT, UPDATE_DEPARTMENT, DELETE_DEPARTMENT } from '@/graphql/mutations'

export default {
  name: 'Departments',
  components: { Card, Button, Input, Select, Textarea, Modal, DataTable },
  setup() {
    const showCreateModal = ref(false)
    const editingDepartment = ref(null)
    const submitting = ref(false)
    const successMessage = ref('')

    // GraphQL Queries
    const { result, loading, error, refetch: refetchDepartments } = useQuery(GET_ALL_DEPARTMENTS)
    const { result: schoolsResult } = useQuery(GET_ALL_SCHOOLS)

    // GraphQL Mutations
    const { mutate: createDepartment } = useMutation(CREATE_DEPARTMENT)
    const { mutate: updateDepartment } = useMutation(UPDATE_DEPARTMENT)
    const { mutate: deleteDepartment } = useMutation(DELETE_DEPARTMENT)

    const departments = computed(() => result.value?.allDepartments || [])
    const schools = computed(() => schoolsResult.value?.allSchools || [])
    const schoolOptions = computed(() => schools.value.map(s => ({ value: s.id, label: `${s.code} - ${s.name}` })))

    watch(error, (err) => {
      if (err) console.error('GraphQL Error:', err)
    })

    const formData = reactive({
      schoolId: '',
      name: '',
      code: '',
      email: '',
      phone: '',
      website: '',
      building: '',
      officeNumber: '',
      description: ''
    })

    const errors = reactive({})

    const columns = [
      { key: 'code', header: 'Code', render: (value) => `<span class="font-mono font-semibold text-gray-900">${value}</span>` },
      {
        key: 'name',
        header: 'Department Name',
        render: (value, row) => `
          <div class="flex items-center">
            <div class="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center mr-3">
              <span class="text-blue-600 text-sm font-bold">${value.charAt(0)}</span>
            </div>
            <div>
              <div class="font-medium text-gray-900">${value}</div>
              <div class="text-sm text-gray-500">${row.school?.name || 'N/A'}</div>
            </div>
          </div>
        `
      },
      { key: 'email', header: 'Email', render: (value) => value || '<span class="text-gray-400">N/A</span>' },
      { key: 'phone', header: 'Phone', render: (value) => value || '<span class="text-gray-400">N/A</span>' },
      {
        key: 'isActive',
        header: 'Status',
        render: (value) => value
          ? '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">Active</span>'
          : '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-gray-100 text-gray-800">Inactive</span>'
      }
    ]

    const actions = (dept) => `
      <div class="flex space-x-2">
        <button onclick="editDepartment('${dept.id}')" class="text-indigo-600 hover:text-indigo-900 font-medium">Edit</button>
        <button onclick="deleteDepartmentAction('${dept.id}')" class="text-red-600 hover:text-red-900 font-medium">Delete</button>
      </div>
    `




    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      if (!formData.name) {
        errors.name = 'Department name is required'
        submitting.value = false
        return
      }
      if (!formData.code) {
        errors.code = 'Department code is required'
        submitting.value = false
        return
      }
      if (!formData.schoolId) {
        errors.schoolId = 'School is required'
        submitting.value = false
        return
      }

      try {
        if (editingDepartment.value) {
          await updateDepartment({
            id: editingDepartment.value.id,
            name: formData.name,
            code: formData.code,
            schoolId: formData.schoolId,
            email: formData.email || null,
            phone: formData.phone || null,
            website: formData.website || null,
            building: formData.building || null,
            officeNumber: formData.officeNumber || null,
            description: formData.description || null
          })
          successMessage.value = 'Department updated successfully!'
        } else {
          await createDepartment({
            name: formData.name,
            code: formData.code,
            schoolId: formData.schoolId,
            email: formData.email || null,
            phone: formData.phone || null,
            website: formData.website || null,
            building: formData.building || null,
            officeNumber: formData.officeNumber || null,
            description: formData.description || null
          })
          successMessage.value = 'Department created successfully!'
        }

        closeModal()
        await refetchDepartments()
        setTimeout(() => { successMessage.value = '' }, 3000)
      } catch (error) {
        console.error('Error submitting department:', error)
        errors.general = error.graphQLErrors?.[0]?.message || 'An error occurred while saving the department'
      } finally {
        submitting.value = false
      }
    }

    const closeModal = () => {
      showCreateModal.value = false
      editingDepartment.value = null
      Object.keys(formData).forEach(key => { formData[key] = '' })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editDepartment = (id) => {
      const dept = departments.value.find(d => d.id === id)
      if (dept) {
        editingDepartment.value = dept
        Object.assign(formData, {
          schoolId: dept.school?.id || '',
          name: dept.name,
          code: dept.code,
          email: dept.email || '',
          phone: dept.phone || '',
          website: dept.website || '',
          building: dept.building || '',
          officeNumber: dept.officeNumber || '',
          description: dept.description || ''
        })
        showCreateModal.value = true
      }
    }

    const deleteDepartmentAction = async (id) => {
      if (confirm('Are you sure you want to delete this department? This action cannot be undone.')) {
        try {
          await deleteDepartment({ id })
          successMessage.value = 'Department deleted successfully!'
          await refetchDepartments()
          setTimeout(() => { successMessage.value = '' }, 3000)
        } catch (error) {
          console.error('Error deleting department:', error)
          alert('Failed to delete department. It may have associated courses.')
        }
      }
    }

    window.editDepartment = editDepartment
    window.deleteDepartmentAction = deleteDepartmentAction

    return {
      departments,
      loading,
      showCreateModal,
      editingDepartment,
      submitting,
      formData,
      errors,
      columns,
      actions,
      successMessage,
      schoolOptions,
      refetchDepartments,
      handleSubmit,
      closeModal
    }
  }
}
</script>
