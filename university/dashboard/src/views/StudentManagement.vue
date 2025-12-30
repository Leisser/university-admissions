<template>
  <div class="min-h-screen bg-gray-50/30 p-6 space-y-8">
    <!-- Enhanced Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-xl font-bold text-gray-900">Student Management</h1>
        <p class="text-sm text-gray-600">Comprehensive student management and academic tracking</p>
      </div>
      <div class="flex items-center space-x-3">
        <Button @click="refreshAllData" variant="outline" size="sm">
          <ArrowPathIcon class="h-4 w-4 mr-2" />
          Refresh
        </Button>
        <Button @click="showQuickActionModal = true" variant="primary">
          <PlusIcon class="h-4 w-4 mr-2" />
          Quick Actions
        </Button>
      </div>
    </div>

    <!-- Enhanced Success Message -->
    <div v-if="successMessage" class="bg-gradient-to-r from-green-50 to-emerald-50 border border-green-200/50 rounded-2xl p-4 backdrop-blur-sm">
      <div class="flex">
        <div class="flex-shrink-0">
          <CheckCircleIcon class="h-5 w-5 text-green-500" />
        </div>
        <div class="ml-3">
          <p class="text-sm font-medium text-green-800">{{ successMessage }}</p>
        </div>
      </div>
    </div>

    <!-- Stats Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
      <StatsCard
        title="Total Students"
        :value="stats.totalStudents"
        color="blue"
        :icon="UserGroupIcon"
        trend="+12 this month"
        @click="activeTab = 'students'"
        class="cursor-pointer hover:scale-105 transition-transform"
      />
      <StatsCard
        title="Active Students"
        :value="stats.activeStudents"
        color="green"
        :icon="CheckCircleIcon"
        trend="+8 this month"
        @click="activeTab = 'students'"
        class="cursor-pointer hover:scale-105 transition-transform"
      />
      <StatsCard
        title="Academic Records"
        :value="stats.academicRecords"
        color="purple"
        :icon="AcademicCapIcon"
        trend="+24 this month"
        @click="activeTab = 'academic-records'"
        class="cursor-pointer hover:scale-105 transition-transform"
      />
      <StatsCard
        title="Guardians"
        :value="stats.guardians"
        color="orange"
        :icon="UserIcon"
        trend="+5 this month"
        @click="activeTab = 'guardians'"
        class="cursor-pointer hover:scale-105 transition-transform"
      />
    </div>

    <!-- Tabs -->
    <div class="bg-white shadow rounded-lg">
      <div class="border-b border-gray-200">
        <nav class="-mb-px flex space-x-8 px-6" aria-label="Tabs">
          <button
            v-for="tab in tabs"
            :key="tab.id"
            @click="activeTab = tab.id"
            :class="[
              activeTab === tab.id
                ? 'border-primary-500 text-primary-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300',
              'whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm flex items-center'
            ]"
          >
            <component :is="tab.icon" class="h-4 w-4 mr-2" />
            {{ tab.name }}
            <span v-if="tab.count !== undefined" class="ml-2 bg-gray-100 text-gray-900 py-0.5 px-2.5 rounded-full text-xs">
              {{ tab.count }}
            </span>
          </button>
        </nav>
      </div>

      <!-- Tab Content -->
      <div class="p-6">
        <!-- Students Tab -->
        <div v-if="activeTab === 'students'">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-medium text-gray-900">Student Management</h2>
            <div class="flex space-x-3">
              <Button @click="exportStudents" variant="outline" size="sm">
                <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
                Export
              </Button>
              <Button @click="showCreateStudentModal = true" variant="primary">
                <PlusIcon class="h-4 w-4 mr-2" />
                Add Student
              </Button>
            </div>
          </div>

          <!-- Student Filters -->
          <Card class="mb-6">
            <div class="p-6">
              <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
                <Input
                  v-model="studentFilters.search"
                  label="Search"
                  placeholder="Search by name, ID, or email"
                />
                <Select
                  v-model="studentFilters.program"
                  label="Program"
                  :options="programOptions"
                  placeholder="All Programs"
                />
                <Select
                  v-model="studentFilters.status"
                  label="Status"
                  :options="statusOptions"
                  placeholder="All Status"
                />
                <div class="flex items-end gap-2">
                  <Button @click="applyStudentFilters" class="flex-1">
                    Apply Filters
                  </Button>
                  <Button @click="clearStudentFilters" variant="outline" class="flex-1">
                    Clear
                  </Button>
                </div>
              </div>
            </div>
          </Card>

          <!-- Students Table -->
          <Card>
            <DataTable
              :columns="studentColumns"
              :data="filteredStudents"
              :loading="loadingStudents"
              :actions="studentActions"
            />
          </Card>
        </div>

        <!-- Academic Records Tab -->
        <div v-if="activeTab === 'academic-records'">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-medium text-gray-900">Academic Records</h2>
            <div class="flex space-x-3">
              <Button @click="exportAcademicRecords" variant="outline" size="sm">
                <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
                Export
              </Button>
              <Button @click="showCreateRecordModal = true" variant="primary">
                <PlusIcon class="h-4 w-4 mr-2" />
                Add Record
              </Button>
            </div>
          </div>

          <!-- Academic Records Content -->
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <!-- Records List -->
            <div class="lg:col-span-2">
              <Card>
                <DataTable
                  :columns="academicRecordColumns"
                  :data="academicRecords"
                  :loading="loadingAcademicRecords"
                  :actions="academicRecordActions"
                />
              </Card>
            </div>

            <!-- Quick Stats -->
            <div class="space-y-6">
              <Card>
                <div class="p-6">
                  <h3 class="text-lg font-medium text-gray-900 mb-4">Academic Performance</h3>
                  <div class="space-y-4">
                    <div class="flex justify-between">
                      <span class="text-sm text-gray-600">Average GPA</span>
                      <span class="text-sm font-medium">{{ stats.averageGPA }}</span>
                    </div>
                    <div class="flex justify-between">
                      <span class="text-sm text-gray-600">Honor Students</span>
                      <span class="text-sm font-medium">{{ stats.honorStudents }}</span>
                    </div>
                    <div class="flex justify-between">
                      <span class="text-sm text-gray-600">At Risk Students</span>
                      <span class="text-sm font-medium text-red-600">{{ stats.atRiskStudents }}</span>
                    </div>
                  </div>
                </div>
              </Card>

              <Card>
                <div class="p-6">
                  <h3 class="text-lg font-medium text-gray-900 mb-4">Quick Actions</h3>
                  <div class="space-y-3">
                    <Button @click="generateTranscripts" variant="outline" size="sm" class="w-full">
                      Generate Transcripts
                    </Button>
                    <Button @click="sendGradeReports" variant="outline" size="sm" class="w-full">
                      Send Grade Reports
                    </Button>
                    <Button @click="updateAcademicStatus" variant="outline" size="sm" class="w-full">
                      Update Academic Status
                    </Button>
                  </div>
                </div>
              </Card>
            </div>
          </div>
        </div>

        <!-- Guardians Tab -->
        <div v-if="activeTab === 'guardians'">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-medium text-gray-900">Guardian Management</h2>
            <div class="flex space-x-3">
              <Button @click="exportGuardians" variant="outline" size="sm">
                <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
                Export
              </Button>
              <Button @click="showCreateGuardianModal = true" variant="primary">
                <PlusIcon class="h-4 w-4 mr-2" />
                Add Guardian
              </Button>
            </div>
          </div>

          <!-- Guardians Table -->
          <Card>
            <DataTable
              :columns="guardianColumns"
              :data="guardians"
              :loading="loadingGuardians"
              :actions="guardianActions"
            />
          </Card>
        </div>

        <!-- Analytics Tab -->
        <div v-if="activeTab === 'analytics'">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-medium text-gray-900">Student Analytics</h2>
            <div class="flex space-x-3">
              <Button @click="generateAnalyticsReport" variant="outline" size="sm">
                <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
                Export Report
              </Button>
              <Button @click="refreshAnalytics" variant="primary">
                <ArrowPathIcon class="h-4 w-4 mr-2" />
                Refresh
              </Button>
            </div>
          </div>

          <!-- Analytics Content -->
          <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <!-- Enrollment Trends -->
            <Card>
              <div class="p-6">
                <h3 class="text-lg font-medium text-gray-900 mb-4">Enrollment Trends</h3>
                <div class="h-64 bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl flex items-center justify-center">
                  <div class="text-center">
                    <ChartBarIcon class="h-12 w-12 text-indigo-400 mx-auto mb-2" />
                    <p class="text-gray-600">Enrollment chart would go here</p>
                  </div>
                </div>
              </div>
            </Card>

            <!-- Program Distribution -->
            <Card>
              <div class="p-6">
                <h3 class="text-lg font-medium text-gray-900 mb-4">Program Distribution</h3>
                <div class="h-64 bg-gradient-to-br from-purple-50 to-pink-50 rounded-xl flex items-center justify-center">
                  <div class="text-center">
                    <CircleStackIcon class="h-12 w-12 text-purple-400 mx-auto mb-2" />
                    <p class="text-gray-600">Program distribution chart would go here</p>
                  </div>
                </div>
              </div>
            </Card>

            <!-- Performance Metrics -->
            <Card>
              <div class="p-6">
                <h3 class="text-lg font-medium text-gray-900 mb-4">Performance Metrics</h3>
                <div class="space-y-4">
                  <div class="flex justify-between items-center">
                    <span class="text-sm text-gray-600">Graduation Rate</span>
                    <div class="flex items-center">
                      <div class="w-32 bg-gray-200 rounded-full h-2 mr-3">
                        <div class="bg-green-600 h-2 rounded-full" style="width: 85%"></div>
                      </div>
                      <span class="text-sm font-medium">85%</span>
                    </div>
                  </div>
                  <div class="flex justify-between items-center">
                    <span class="text-sm text-gray-600">Retention Rate</span>
                    <div class="flex items-center">
                      <div class="w-32 bg-gray-200 rounded-full h-2 mr-3">
                        <div class="bg-blue-600 h-2 rounded-full" style="width: 92%"></div>
                      </div>
                      <span class="text-sm font-medium">92%</span>
                    </div>
                  </div>
                  <div class="flex justify-between items-center">
                    <span class="text-sm text-gray-600">Satisfaction Rate</span>
                    <div class="flex items-center">
                      <div class="w-32 bg-gray-200 rounded-full h-2 mr-3">
                        <div class="bg-purple-600 h-2 rounded-full" style="width: 88%"></div>
                      </div>
                      <span class="text-sm font-medium">88%</span>
                    </div>
                  </div>
                </div>
              </div>
            </Card>

            <!-- Recent Activity -->
            <Card>
              <div class="p-6">
                <h3 class="text-lg font-medium text-gray-900 mb-4">Recent Activity</h3>
                <div class="space-y-4">
                  <div v-for="activity in recentActivity" :key="activity.id" class="flex items-center space-x-3">
                    <div class="w-8 h-8 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-full flex items-center justify-center">
                      <span class="text-white text-xs font-bold">{{ activity.type.charAt(0) }}</span>
                    </div>
                    <div class="flex-1">
                      <p class="text-sm font-medium text-gray-900">{{ activity.title }}</p>
                      <p class="text-xs text-gray-500">{{ activity.time }}</p>
                    </div>
                  </div>
                </div>
              </div>
            </Card>
          </div>
        </div>

        <!-- Bulk Operations Tab -->
        <div v-if="activeTab === 'bulk-operations'">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-medium text-gray-900">Bulk Operations</h2>
            <Button @click="showBulkOperationModal = true" variant="primary">
              <PlusIcon class="h-4 w-4 mr-2" />
              New Bulk Operation
            </Button>
          </div>

          <!-- Bulk Operations Content -->
          <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <!-- Available Operations -->
            <Card>
              <div class="p-6">
                <h3 class="text-lg font-medium text-gray-900 mb-4">Available Operations</h3>
                <div class="space-y-4">
                  <div class="border border-gray-200 rounded-lg p-4 hover:border-indigo-300 cursor-pointer" @click="showBulkImportModal = true">
                    <div class="flex items-center space-x-3">
                      <div class="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
                        <ArrowUpTrayIcon class="h-5 w-5 text-blue-600" />
                      </div>
                      <div>
                        <h4 class="font-medium text-gray-900">Import Students</h4>
                        <p class="text-sm text-gray-600">Bulk import students from CSV/Excel</p>
                      </div>
                    </div>
                  </div>

                  <div class="border border-gray-200 rounded-lg p-4 hover:border-indigo-300 cursor-pointer" @click="showBulkUpdateModal = true">
                    <div class="flex items-center space-x-3">
                      <div class="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center">
                        <PencilIcon class="h-5 w-5 text-green-600" />
                      </div>
                      <div>
                        <h4 class="font-medium text-gray-900">Bulk Update</h4>
                        <p class="text-sm text-gray-600">Update multiple student records</p>
                      </div>
                    </div>
                  </div>

                  <div class="border border-gray-200 rounded-lg p-4 hover:border-indigo-300 cursor-pointer" @click="showBulkExportModal = true">
                    <div class="flex items-center space-x-3">
                      <div class="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center">
                        <ArrowDownTrayIcon class="h-5 w-5 text-purple-600" />
                      </div>
                      <div>
                        <h4 class="font-medium text-gray-900">Export Data</h4>
                        <p class="text-sm text-gray-600">Export student data in various formats</p>
                      </div>
                    </div>
                  </div>

                  <div class="border border-gray-200 rounded-lg p-4 hover:border-indigo-300 cursor-pointer" @click="showBulkNotificationModal = true">
                    <div class="flex items-center space-x-3">
                      <div class="w-10 h-10 bg-orange-100 rounded-lg flex items-center justify-center">
                        <BellIcon class="h-5 w-5 text-orange-600" />
                      </div>
                      <div>
                        <h4 class="font-medium text-gray-900">Send Notifications</h4>
                        <p class="text-sm text-gray-600">Send bulk notifications to students</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </Card>

            <!-- Operation History -->
            <Card>
              <div class="p-6">
                <h3 class="text-lg font-medium text-gray-900 mb-4">Operation History</h3>
                <div class="space-y-4">
                  <div v-for="operation in operationHistory" :key="operation.id" class="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div class="flex items-center space-x-3">
                      <div :class="`w-8 h-8 rounded-full flex items-center justify-center ${getOperationStatusColor(operation.status)}`">
                        <component :is="getOperationIcon(operation.type)" class="h-4 w-4" />
                      </div>
                      <div>
                        <p class="text-sm font-medium text-gray-900">{{ operation.name }}</p>
                        <p class="text-xs text-gray-500">{{ operation.date }}</p>
                      </div>
                    </div>
                    <span :class="`px-2 py-1 text-xs font-medium rounded-full ${getOperationStatusBadge(operation.status)}`">
                      {{ operation.status }}
                    </span>
                  </div>
                </div>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </div>

    <!-- Modals -->
    <CreateStudentModal
      :show="showCreateStudentModal"
      :submitting="submittingStudent"
      @close="closeStudentModal"
      @submit="handleStudentSubmit"
    />
    
    <!-- Other modals would go here -->
    <!-- Create Record Modal, Create Guardian Modal, etc. -->
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import DataTable from '@/components/ui/DataTable.vue'
import StatsCard from '@/components/ui/StatsCard.vue'
import CreateStudentModal from '@/components/students/CreateStudentModal.vue'
import {
  ArrowPathIcon,
  PlusIcon,
  CheckCircleIcon,
  UserGroupIcon,
  AcademicCapIcon,
  UserIcon,
  ArrowDownTrayIcon,
  ChartBarIcon,
  CircleStackIcon,
  ArrowUpTrayIcon,
  PencilIcon,
  BellIcon
} from '@heroicons/vue/24/outline'

const router = useRouter()

// State
const activeTab = ref('students')
const successMessage = ref('')
const loadingStudents = ref(false)
const loadingAcademicRecords = ref(false)
const loadingGuardians = ref(false)

// Modal states
const showCreateStudentModal = ref(false)
const showCreateRecordModal = ref(false)
const showCreateGuardianModal = ref(false)
const showBulkOperationModal = ref(false)
const showBulkImportModal = ref(false)
const showBulkUpdateModal = ref(false)
const showBulkExportModal = ref(false)
const showBulkNotificationModal = ref(false)
const showQuickActionModal = ref(false)

// Data
const students = ref([])
const academicRecords = ref([])
const guardians = ref([])
const programOptions = ref([])
const statusOptions = ref([
  { value: '', label: 'All Status' },
  { value: 'active', label: 'Active' },
  { value: 'inactive', label: 'Inactive' },
  { value: 'graduated', label: 'Graduated' },
  { value: 'suspended', label: 'Suspended' }
])

// Stats
const stats = ref({
  totalStudents: 0,
  activeStudents: 0,
  academicRecords: 0,
  guardians: 0,
  averageGPA: '3.2',
  honorStudents: 45,
  atRiskStudents: 12
})

// Filters
const studentFilters = reactive({
  search: '',
  program: '',
  status: ''
})

// Recent Activity
const recentActivity = ref([
  { id: 1, type: 'Enrollment', title: 'New student enrolled in Computer Science', time: '2 hours ago' },
  { id: 2, type: 'Grade', title: 'Grades updated for 15 students', time: '4 hours ago' },
  { id: 3, type: 'Guardian', title: 'Guardian information updated', time: '6 hours ago' }
])

// Operation History
const operationHistory = ref([
  { id: 1, name: 'Student Import', type: 'import', status: 'completed', date: '2024-01-15' },
  { id: 2, name: 'Bulk Grade Update', type: 'update', status: 'in_progress', date: '2024-01-14' },
  { id: 3, name: 'Guardian Export', type: 'export', status: 'completed', date: '2024-01-13' }
])

// Tabs configuration
const tabs = computed(() => [
  { id: 'students', name: 'Students', icon: 'UserGroupIcon', count: students.value.length },
  { id: 'academic-records', name: 'Academic Records', icon: 'AcademicCapIcon', count: academicRecords.value.length },
  { id: 'guardians', name: 'Guardians', icon: 'UserIcon', count: guardians.value.length },
  { id: 'analytics', name: 'Analytics', icon: 'ChartBarIcon' },
  { id: 'bulk-operations', name: 'Bulk Operations', icon: 'ArrowUpTrayIcon' }
])

// Table columns
const studentColumns = [
  { key: 'name', header: 'Student Name' },
  { key: 'student_id', header: 'Student ID' },
  { key: 'program', header: 'Program' },
  { key: 'status', header: 'Status' },
  { key: 'enrollment_date', header: 'Enrollment Date' }
]

const academicRecordColumns = [
  { key: 'student', header: 'Student' },
  { key: 'course', header: 'Course' },
  { key: 'grade', header: 'Grade' },
  { key: 'semester', header: 'Semester' },
  { key: 'year', header: 'Year' }
]

const guardianColumns = [
  { key: 'name', header: 'Guardian Name' },
  { key: 'relationship', header: 'Relationship' },
  { key: 'student', header: 'Student' },
  { key: 'phone', header: 'Phone' },
  { key: 'email', header: 'Email' }
]

// Actions
const studentActions = (student) => `
  <div class="flex space-x-2">
    <button onclick="viewStudent('${student.id}')" class="text-primary-600 hover:text-primary-900">View</button>
    <button onclick="editStudent('${student.id}')" class="text-indigo-600 hover:text-indigo-900">Edit</button>
    <button onclick="deleteStudent('${student.id}')" class="text-red-600 hover:text-red-900">Delete</button>
  </div>
`

const academicRecordActions = (record) => `
  <div class="flex space-x-2">
    <button onclick="viewRecord('${record.id}')" class="text-primary-600 hover:text-primary-900">View</button>
    <button onclick="editRecord('${record.id}')" class="text-indigo-600 hover:text-indigo-900">Edit</button>
  </div>
`

const guardianActions = (guardian) => `
  <div class="flex space-x-2">
    <button onclick="viewGuardian('${guardian.id}')" class="text-primary-600 hover:text-primary-900">View</button>
    <button onclick="editGuardian('${guardian.id}')" class="text-indigo-600 hover:text-indigo-900">Edit</button>
    <button onclick="deleteGuardian('${guardian.id}')" class="text-red-600 hover:text-red-900">Delete</button>
  </div>
`

// Computed
const filteredStudents = computed(() => {
  let filtered = [...students.value]
  
  if (studentFilters.search) {
    const search = studentFilters.search.toLowerCase()
    filtered = filtered.filter(student => 
      student.name.toLowerCase().includes(search) ||
      student.student_id.toLowerCase().includes(search) ||
      student.email.toLowerCase().includes(search)
    )
  }
  
  if (studentFilters.program) {
    filtered = filtered.filter(student => student.program_id === studentFilters.program)
  }
  
  if (studentFilters.status) {
    filtered = filtered.filter(student => student.status === studentFilters.status)
  }
  
  return filtered
})

// Functions
const fetchStudents = async () => {
  loadingStudents.value = true
  try {
    const response = await api.get('/admissions/students/')
    students.value = response.data.results || response.data || []
    stats.value.totalStudents = students.value.length
    stats.value.activeStudents = students.value.filter(s => s.status === 'active').length
  } catch (error) {
    console.error('Error fetching students:', error)
  } finally {
    loadingStudents.value = false
  }
}

const fetchAcademicRecords = async () => {
  loadingAcademicRecords.value = true
  try {
    const response = await api.get('/admissions/academic-records/')
    academicRecords.value = response.data.results || response.data || []
    stats.value.academicRecords = academicRecords.value.length
  } catch (error) {
    console.error('Error fetching academic records:', error)
  } finally {
    loadingAcademicRecords.value = false
  }
}

const fetchGuardians = async () => {
  loadingGuardians.value = true
  try {
    const response = await api.get('/admissions/guardians/')
    guardians.value = response.data.results || response.data || []
    stats.value.guardians = guardians.value.length
  } catch (error) {
    console.error('Error fetching guardians:', error)
  } finally {
    loadingGuardians.value = false
  }
}

const fetchPrograms = async () => {
  try {
    const response = await api.get('/admissions/programs/')
    const programs = response.data.results || response.data || []
    programOptions.value = [
      { value: '', label: 'All Programs' },
      ...programs.map(program => ({
        value: program.id,
        label: program.name
      }))
    ]
  } catch (error) {
    console.error('Error fetching programs:', error)
  }
}

const refreshAllData = () => {
  fetchStudents()
  fetchAcademicRecords()
  fetchGuardians()
}

const applyStudentFilters = () => {
  // Filters are applied automatically via computed property
}

const clearStudentFilters = () => {
  studentFilters.search = ''
  studentFilters.program = ''
  studentFilters.status = ''
}

// Export functions
const exportStudents = () => {
  console.log('Exporting students...')
}

const exportAcademicRecords = () => {
  console.log('Exporting academic records...')
}

const exportGuardians = () => {
  console.log('Exporting guardians...')
}

// Analytics functions
const generateAnalyticsReport = () => {
  console.log('Generating analytics report...')
}

const refreshAnalytics = () => {
  console.log('Refreshing analytics...')
}

// Bulk operation functions
const generateTranscripts = () => {
  console.log('Generating transcripts...')
}

const sendGradeReports = () => {
  console.log('Sending grade reports...')
}

const updateAcademicStatus = () => {
  console.log('Updating academic status...')
}

// Student creation functions
const submittingStudent = ref(false)

const closeStudentModal = () => {
  showCreateStudentModal.value = false
}

const handleStudentSubmit = async (studentData) => {
  submittingStudent.value = true
  try {
    // Create user first
    const userData = {
      first_name: studentData.first_name,
      last_name: studentData.last_name,
      email: studentData.email,
      password: 'defaultpassword123' // This should be changed by the student
    }
    
    const userResponse = await api.post('/users/', userData)
    
    // Create student with the user
    const studentPayload = {
      user: userResponse.data.id,
      university: studentData.university,
      program: studentData.program,
      intake: studentData.intake,
      status: studentData.status,
      current_year: studentData.current_year,
      current_semester: studentData.current_semester,
      phone_number: studentData.phone_number,
      address: studentData.address,
      emergency_contact_name: studentData.emergency_contact_name,
      emergency_contact_phone: studentData.emergency_contact_phone
    }
    
    await api.post('/admissions/students/', studentPayload)
    
    successMessage.value = 'Student created successfully!'
    setTimeout(() => { successMessage.value = '' }, 3000)
    
    closeStudentModal()
    fetchStudents()
  } catch (error) {
    console.error('Error creating student:', error)
    // Handle error - could show error message
  } finally {
    submittingStudent.value = false
  }
}

// Utility functions
const getOperationStatusColor = (status) => {
  const colors = {
    completed: 'bg-green-100 text-green-600',
    in_progress: 'bg-blue-100 text-blue-600',
    failed: 'bg-red-100 text-red-600'
  }
  return colors[status] || 'bg-gray-100 text-gray-600'
}

const getOperationIcon = (type) => {
  const icons = {
    import: 'ArrowUpTrayIcon',
    export: 'ArrowDownTrayIcon',
    update: 'PencilIcon'
  }
  return icons[type] || 'CogIcon'
}

const getOperationStatusBadge = (status) => {
  const badges = {
    completed: 'bg-green-100 text-green-800',
    in_progress: 'bg-blue-100 text-blue-800',
    failed: 'bg-red-100 text-red-800'
  }
  return badges[status] || 'bg-gray-100 text-gray-800'
}

// Global functions for actions
window.viewStudent = (id) => console.log('View student:', id)
window.editStudent = (id) => console.log('Edit student:', id)
window.deleteStudent = (id) => console.log('Delete student:', id)
window.viewRecord = (id) => console.log('View record:', id)
window.editRecord = (id) => console.log('Edit record:', id)
window.viewGuardian = (id) => console.log('View guardian:', id)
window.editGuardian = (id) => console.log('Edit guardian:', id)
window.deleteGuardian = (id) => console.log('Delete guardian:', id)

onMounted(() => {
  fetchStudents()
  fetchAcademicRecords()
  fetchGuardians()
  fetchPrograms()
})
</script>
