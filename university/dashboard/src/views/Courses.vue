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
        <h1 class="text-2xl font-bold text-gray-900">Courses</h1>
        <p class="text-gray-600">Manage academic courses</p>
      </div>
      <div class="flex space-x-3">
        <Button variant="secondary" @click="refetchCourses" :loading="loading">Refresh</Button>
        <Button @click="showCreateModal = true">Create Course</Button>
      </div>
    </div>

    <!-- Filters -->
    <Card>
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Select v-model="filters.departmentId" label="Filter by Department" :options="departmentOptions" placeholder="All Departments" />
        <Select v-model="filters.level" label="Filter by Level" :options="levelOptions" placeholder="All Levels" />
        <div class="flex items-end">
          <Button variant="outline" @click="clearFilters" class="w-full">Clear Filters</Button>
        </div>
      </div>
    </Card>

    <!-- Courses Table -->
    <Card>
      <DataTable :columns="columns" :data="filteredCourses" :loading="loading" :actions="actions" />
    </Card>

    <!-- Create/Edit Modal -->
    <Modal :is-open="showCreateModal || !!editingCourse" :title="editingCourse ? 'Edit Course' : 'Create Course'" size="lg" @close="closeModal">
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <div class="grid grid-cols-2 gap-4">
          <Input v-model="formData.code" label="Course Code" placeholder="e.g., CS101" :error="errors.code" required />
          <Input v-model="formData.title" label="Course Title" placeholder="e.g., Introduction to Programming" :error="errors.title" required />
        </div>

        <Select v-model="formData.departmentId" label="Department" :options="departmentOptions" :error="errors.departmentId" required />

        <div class="grid grid-cols-3 gap-4">
          <Input v-model.number="formData.credits" label="Credits" type="number" min="1" max="12" :error="errors.credits" required />
          <Select v-model="formData.level" label="Level" :options="levelOptions" :error="errors.level" required />
          <Select v-model="formData.gradingType" label="Grading Type" :options="gradingTypeOptions" :error="errors.gradingType" />
        </div>

        <Select v-model="formData.deliveryMode" label="Delivery Mode" :options="deliveryModeOptions" :error="errors.deliveryMode" />

        <div class="grid grid-cols-2 gap-4">
          <Input v-model.number="formData.contactHours" label="Contact Hours" type="number" min="0" :error="errors.contactHours" />
          <Input v-model.number="formData.labHours" label="Lab Hours" type="number" min="0" :error="errors.labHours" />
        </div>

        <Textarea v-model="formData.description" label="Description" placeholder="Enter course description..." :error="errors.description" rows="4" />

        <div class="flex justify-end space-x-3 pt-4">
          <Button type="button" variant="outline" @click="closeModal">Cancel</Button>
          <Button type="submit" :loading="submitting">{{ editingCourse ? 'Update Course' : 'Create Course' }}</Button>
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
import { GET_ALL_COURSES, GET_ALL_DEPARTMENTS } from '@/graphql/queries'
import { CREATE_COURSE, UPDATE_COURSE, DELETE_COURSE } from '@/graphql/mutations'

export default {
  name: 'Courses',
  components: { Card, Button, Input, Select, Textarea, Modal, DataTable },
  setup() {
    const showCreateModal = ref(false)
    const editingCourse = ref(null)
    const submitting = ref(false)
    const successMessage = ref('')

    const filters = reactive({
      departmentId: '',
      level: ''
    })

    // GraphQL Queries
    const { result, loading, error, refetch: refetchCourses } = useQuery(GET_ALL_COURSES)
    const { result: departmentsResult } = useQuery(GET_ALL_DEPARTMENTS)

    // GraphQL Mutations
    const { mutate: createCourse } = useMutation(CREATE_COURSE)
    const { mutate: updateCourse } = useMutation(UPDATE_COURSE)
    const { mutate: deleteCourse } = useMutation(DELETE_COURSE)

    const courses = computed(() => result.value?.allCourses || [])
    const departments = computed(() => departmentsResult.value?.allDepartments || [])

    const departmentOptions = computed(() => [
      { value: '', label: 'All Departments' },
      ...departments.value.map(d => ({ value: d.id, label: `${d.code} - ${d.name}` }))
    ])

    const levelOptions = [
      { value: '', label: 'All Levels' },
      { value: '100', label: '100 - First Year' },
      { value: '200', label: '200 - Second Year' },
      { value: '300', label: '300 - Third Year' },
      { value: '400', label: '400 - Fourth Year' },
      { value: '500', label: '500 - Graduate' }
    ]

    const gradingTypeOptions = [
      { value: 'LETTER', label: 'Letter Grade' },
      { value: 'PASS_FAIL', label: 'Pass/Fail' },
      { value: 'NUMERIC', label: 'Numeric' }
    ]

    const deliveryModeOptions = [
      { value: 'IN_PERSON', label: 'In Person' },
      { value: 'ONLINE', label: 'Online' },
      { value: 'HYBRID', label: 'Hybrid' },
      { value: 'BLENDED', label: 'Blended' }
    ]




    const filteredCourses = computed(() => {
      let filtered = courses.value
      if (filters.departmentId) {
        filtered = filtered.filter(c => c.department?.id === filters.departmentId)
      }
      if (filters.level) {
        filtered = filtered.filter(c => c.level?.toString() === filters.level)
      }
      return filtered
    })

    const clearFilters = () => {
      filters.departmentId = ''
      filters.level = ''
    }

    watch(error, (err) => {
      if (err) console.error('GraphQL Error:', err)
    })

    const formData = reactive({
      departmentId: '',
      code: '',
      title: '',
      credits: 3,
      level: '100',
      gradingType: 'LETTER',
      deliveryMode: 'IN_PERSON',
      contactHours: 0,
      labHours: 0,
      description: ''
    })

    const errors = reactive({})

    const columns = [
      { key: 'code', header: 'Code', render: (value) => `<span class="font-mono font-semibold text-indigo-600">${value}</span>` },
      {
        key: 'title',
        header: 'Course Title',
        render: (value, row) => `
          <div>
            <div class="font-medium text-gray-900">${value}</div>
            <div class="text-sm text-gray-500">${row.department?.name || 'N/A'}</div>
          </div>
        `
      },
      { key: 'credits', header: 'Credits', render: (value) => `<span class="font-semibold">${value}</span>` },
      { key: 'level', header: 'Level', render: (value) => `<span class="text-gray-700">${value}</span>` },
      {
        key: 'isActive',
        header: 'Status',
        render: (value) => value
          ? '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">Active</span>'
          : '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-gray-100 text-gray-800">Inactive</span>'
      }
    ]

    const actions = (course) => `
      <div class="flex space-x-2">
        <button onclick="editCourse('${course.id}')" class="text-indigo-600 hover:text-indigo-900 font-medium">Edit</button>
        <button onclick="deleteCourseAction('${course.id}')" class="text-red-600 hover:text-red-900 font-medium">Delete</button>
      </div>
    `

    const handleSubmit = async () => {
      submitting.value = true
      Object.keys(errors).forEach(key => delete errors[key])

      if (!formData.code) {
        errors.code = 'Course code is required'
        submitting.value = false
        return
      }
      if (!formData.title) {
        errors.title = 'Course title is required'
        submitting.value = false
        return
      }
      if (!formData.departmentId) {
        errors.departmentId = 'Department is required'
        submitting.value = false
        return
      }

      try {
        if (editingCourse.value) {
          await updateCourse({
            id: editingCourse.value.id,
            code: formData.code,
            title: formData.title,
            departmentId: formData.departmentId,
            credits: parseInt(formData.credits),
            level: parseInt(formData.level),
            description: formData.description || null
          })
          successMessage.value = 'Course updated successfully!'
        } else {
          await createCourse({
            code: formData.code,
            title: formData.title,
            departmentId: formData.departmentId,
            credits: parseInt(formData.credits),
            level: parseInt(formData.level),
            description: formData.description || null
          })
          successMessage.value = 'Course created successfully!'
        }

        closeModal()
        await refetchCourses()
        setTimeout(() => { successMessage.value = '' }, 3000)
      } catch (error) {
        console.error('Error submitting course:', error)
        errors.general = error.graphQLErrors?.[0]?.message || 'An error occurred while saving the course'
      } finally {
        submitting.value = false
      }
    }

    const closeModal = () => {
      showCreateModal.value = false
      editingCourse.value = null
      Object.assign(formData, {
        departmentId: '',
        code: '',
        title: '',
        credits: 3,
        level: '100',
        gradingType: 'LETTER',
        deliveryMode: 'IN_PERSON',
        contactHours: 0,
        labHours: 0,
        description: ''
      })
      Object.keys(errors).forEach(key => delete errors[key])
    }

    const editCourse = (id) => {
      const course = courses.value.find(c => c.id === id)
      if (course) {
        editingCourse.value = course
        Object.assign(formData, {
          departmentId: course.department?.id || '',
          code: course.code,
          title: course.title,
          credits: course.credits,
          level: course.level?.toString() || '100',
          gradingType: course.gradingType || 'LETTER',
          deliveryMode: course.deliveryMode || 'IN_PERSON',
          contactHours: course.contactHours || 0,
          labHours: course.labHours || 0,
          description: course.description || ''
        })
        showCreateModal.value = true
      }
    }

    const deleteCourseAction = async (id) => {
      if (confirm('Are you sure you want to delete this course? This action cannot be undone.')) {
        try {
          await deleteCourse({ id })
          successMessage.value = 'Course deleted successfully!'
          await refetchCourses()
          setTimeout(() => { successMessage.value = '' }, 3000)
        } catch (error) {
          console.error('Error deleting course:', error)
          alert('Failed to delete course. It may have associated sections.')
        }
      }
    }

    window.editCourse = editCourse
    window.deleteCourseAction = deleteCourseAction

    return {
      courses,
      filteredCourses,
      loading,
      showCreateModal,
      editingCourse,
      submitting,
      formData,
      errors,
      columns,
      actions,
      successMessage,
      filters,
      departmentOptions,
      levelOptions,
      gradingTypeOptions,
      deliveryModeOptions,
      refetchCourses,
      clearFilters,
      handleSubmit,
      closeModal
    }
  }
}
</script>
