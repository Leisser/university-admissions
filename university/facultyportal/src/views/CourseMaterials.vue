<template>
  <div class="space-y-6">
    <div class="flex items-center space-x-4">
      <router-link to="/teaching-assignments" class="text-blue-600 hover:text-blue-800">
        ← Back to Assignments
      </router-link>
    </div>

    <!-- Course Info -->
    <div class="card bg-gradient-to-r from-indigo-500 to-purple-600 text-white">
      <h1 class="text-2xl font-bold mb-2">Course Materials</h1>
      <p class="text-lg">Manage syllabus, assignments, and course resources</p>
    </div>

    <!-- Success Message -->
    <div v-if="successMessage" class="bg-green-50 border border-green-200 rounded-md p-4">
      <p class="text-sm text-green-800">{{ successMessage }}</p>
    </div>

    <!-- Tabs -->
    <div class="card">
      <div class="border-b border-gray-200">
        <nav class="-mb-px flex space-x-8">
          <button
            v-for="tab in tabs"
            :key="tab.id"
            @click="activeTab = tab.id"
            :class="[
              'py-4 px-1 border-b-2 font-medium text-sm',
              activeTab === tab.id
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            ]"
          >
            {{ tab.name }}
          </button>
        </nav>
      </div>

      <!-- Syllabus Tab -->
      <div v-if="activeTab === 'syllabus'" class="mt-6">
        <div class="space-y-4">
          <div>
            <label class="label">Course Description</label>
            <textarea v-model="syllabus.description" rows="4" class="input" placeholder="Enter course description"></textarea>
          </div>
          <div>
            <label class="label">Learning Objectives</label>
            <textarea v-model="syllabus.objectives" rows="4" class="input" placeholder="Enter learning objectives"></textarea>
          </div>
          <div>
            <label class="label">Required Textbooks</label>
            <textarea v-model="syllabus.textbooks" rows="3" class="input" placeholder="Enter required textbooks"></textarea>
          </div>
          <div>
            <label class="label">Grading Policy</label>
            <textarea v-model="syllabus.gradingPolicy" rows="4" class="input" placeholder="Enter grading policy"></textarea>
          </div>
          <div>
            <label class="label">Office Hours</label>
            <input v-model="syllabus.officeHours" type="text" class="input" placeholder="e.g., Mon/Wed 2-4 PM" />
          </div>
          <button @click="saveSyllabus" class="btn btn-primary">Save Syllabus</button>
        </div>
      </div>

      <!-- Assignments Tab -->
      <div v-if="activeTab === 'assignments'" class="mt-6">
        <div class="mb-4">
          <button @click="showAddAssignment = true" class="btn btn-primary">Add Assignment</button>
        </div>

        <div v-if="assignments.length === 0" class="text-center py-8">
          <p class="text-gray-500">No assignments yet</p>
        </div>

        <div v-else class="space-y-4">
          <div
            v-for="assignment in assignments"
            :key="assignment.id"
            class="border border-gray-200 rounded-lg p-4"
          >
            <div class="flex justify-between items-start">
              <div>
                <h3 class="font-semibold text-gray-900">{{ assignment.title }}</h3>
                <p class="text-sm text-gray-600 mt-1">{{ assignment.description }}</p>
                <p class="text-sm text-gray-500 mt-2">
                  Due: {{ formatDate(assignment.dueDate) }} | Points: {{ assignment.points }}
                </p>
              </div>
              <div class="flex space-x-2">
                <button @click="editAssignment(assignment)" class="btn btn-secondary text-sm">Edit</button>
                <button @click="deleteAssignment(assignment.id)" class="btn btn-danger text-sm">Delete</button>
              </div>
            </div>
          </div>
        </div>

        <!-- Add Assignment Modal -->
        <div v-if="showAddAssignment" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div class="bg-white rounded-lg p-6 max-w-md w-full">
            <h3 class="text-lg font-semibold text-gray-900 mb-4">Add Assignment</h3>
            <div class="space-y-4">
              <div>
                <label class="label">Title</label>
                <input v-model="newAssignment.title" type="text" class="input" />
              </div>
              <div>
                <label class="label">Description</label>
                <textarea v-model="newAssignment.description" rows="3" class="input"></textarea>
              </div>
              <div>
                <label class="label">Due Date</label>
                <input v-model="newAssignment.dueDate" type="date" class="input" />
              </div>
              <div>
                <label class="label">Points</label>
                <input v-model.number="newAssignment.points" type="number" class="input" />
              </div>
              <div class="flex space-x-3">
                <button @click="addAssignment" class="btn btn-primary">Add</button>
                <button @click="showAddAssignment = false" class="btn btn-secondary">Cancel</button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Resources Tab -->
      <div v-if="activeTab === 'resources'" class="mt-6">
        <div class="mb-4">
          <button @click="showAddResource = true" class="btn btn-primary">Upload Resource</button>
        </div>

        <div v-if="resources.length === 0" class="text-center py-8">
          <p class="text-gray-500">No resources uploaded yet</p>
        </div>

        <div v-else class="space-y-3">
          <div
            v-for="resource in resources"
            :key="resource.id"
            class="flex items-center justify-between border border-gray-200 rounded-lg p-4"
          >
            <div class="flex items-center space-x-3">
              <div class="flex-shrink-0 w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
                <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                </svg>
              </div>
              <div>
                <h3 class="font-medium text-gray-900">{{ resource.name }}</h3>
                <p class="text-sm text-gray-500">{{ resource.type }} | {{ resource.size }}</p>
              </div>
            </div>
            <div class="flex space-x-2">
              <button class="btn btn-secondary text-sm">Download</button>
              <button @click="deleteResource(resource.id)" class="btn btn-danger text-sm">Delete</button>
            </div>
          </div>
        </div>

        <!-- Add Resource Modal -->
        <div v-if="showAddResource" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div class="bg-white rounded-lg p-6 max-w-md w-full">
            <h3 class="text-lg font-semibold text-gray-900 mb-4">Upload Resource</h3>
            <div class="space-y-4">
              <div>
                <label class="label">Resource Name</label>
                <input v-model="newResource.name" type="text" class="input" />
              </div>
              <div>
                <label class="label">File</label>
                <input type="file" class="input" @change="handleFileUpload" />
              </div>
              <div class="flex space-x-3">
                <button @click="addResource" class="btn btn-primary">Upload</button>
                <button @click="showAddResource = false" class="btn btn-secondary">Cancel</button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Announcements Tab -->
      <div v-if="activeTab === 'announcements'" class="mt-6">
        <div class="mb-4">
          <button @click="showAddAnnouncement = true" class="btn btn-primary">Post Announcement</button>
        </div>

        <div v-if="announcements.length === 0" class="text-center py-8">
          <p class="text-gray-500">No announcements yet</p>
        </div>

        <div v-else class="space-y-4">
          <div
            v-for="announcement in announcements"
            :key="announcement.id"
            class="border border-gray-200 rounded-lg p-4"
          >
            <div class="flex justify-between items-start">
              <div>
                <h3 class="font-semibold text-gray-900">{{ announcement.title }}</h3>
                <p class="text-sm text-gray-600 mt-1">{{ announcement.content }}</p>
                <p class="text-sm text-gray-500 mt-2">Posted: {{ formatDate(announcement.date) }}</p>
              </div>
              <button @click="deleteAnnouncement(announcement.id)" class="btn btn-danger text-sm">Delete</button>
            </div>
          </div>
        </div>

        <!-- Add Announcement Modal -->
        <div v-if="showAddAnnouncement" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div class="bg-white rounded-lg p-6 max-w-md w-full">
            <h3 class="text-lg font-semibold text-gray-900 mb-4">Post Announcement</h3>
            <div class="space-y-4">
              <div>
                <label class="label">Title</label>
                <input v-model="newAnnouncement.title" type="text" class="input" />
              </div>
              <div>
                <label class="label">Content</label>
                <textarea v-model="newAnnouncement.content" rows="4" class="input"></textarea>
              </div>
              <div class="flex space-x-3">
                <button @click="addAnnouncement" class="btn btn-primary">Post</button>
                <button @click="showAddAnnouncement = false" class="btn btn-secondary">Cancel</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const sectionId = ref(route.params.sectionId)

const activeTab = ref('syllabus')
const successMessage = ref('')

const tabs = [
  { id: 'syllabus', name: 'Syllabus' },
  { id: 'assignments', name: 'Assignments' },
  { id: 'resources', name: 'Resources' },
  { id: 'announcements', name: 'Announcements' }
]

// Syllabus
const syllabus = reactive({
  description: '',
  objectives: '',
  textbooks: '',
  gradingPolicy: '',
  officeHours: ''
})

const saveSyllabus = () => {
  successMessage.value = 'Syllabus saved successfully'
  setTimeout(() => successMessage.value = '', 3000)
}

// Assignments
const assignments = ref([])
const showAddAssignment = ref(false)
const newAssignment = reactive({
  title: '',
  description: '',
  dueDate: '',
  points: 0
})

const addAssignment = () => {
  assignments.value.push({
    id: Date.now(),
    ...newAssignment
  })
  showAddAssignment.value = false
  newAssignment.title = ''
  newAssignment.description = ''
  newAssignment.dueDate = ''
  newAssignment.points = 0
  successMessage.value = 'Assignment added successfully'
  setTimeout(() => successMessage.value = '', 3000)
}

const deleteAssignment = (id) => {
  assignments.value = assignments.value.filter(a => a.id !== id)
}

// Resources
const resources = ref([])
const showAddResource = ref(false)
const newResource = reactive({
  name: '',
  file: null
})

const handleFileUpload = (event) => {
  newResource.file = event.target.files[0]
}

const addResource = () => {
  if (newResource.file) {
    resources.value.push({
      id: Date.now(),
      name: newResource.name || newResource.file.name,
      type: newResource.file.type,
      size: `${(newResource.file.size / 1024).toFixed(2)} KB`
    })
    showAddResource.value = false
    newResource.name = ''
    newResource.file = null
    successMessage.value = 'Resource uploaded successfully'
    setTimeout(() => successMessage.value = '', 3000)
  }
}

const deleteResource = (id) => {
  resources.value = resources.value.filter(r => r.id !== id)
}

// Announcements
const announcements = ref([])
const showAddAnnouncement = ref(false)
const newAnnouncement = reactive({
  title: '',
  content: ''
})

const addAnnouncement = () => {
  announcements.value.push({
    id: Date.now(),
    ...newAnnouncement,
    date: new Date().toISOString()
  })
  showAddAnnouncement.value = false
  newAnnouncement.title = ''
  newAnnouncement.content = ''
  successMessage.value = 'Announcement posted successfully'
  setTimeout(() => successMessage.value = '', 3000)
}

const deleteAnnouncement = (id) => {
  announcements.value = announcements.value.filter(a => a.id !== id)
}

const formatDate = (dateString) => {
  if (!dateString) return 'N/A'
  return new Date(dateString).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' })
}
</script>

