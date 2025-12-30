<template>
  <div class="min-h-screen bg-gray-50/30 p-6 space-y-8">
    <!-- Enhanced Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-xl font-bold text-gray-900">Program Management</h1>
        <p class="text-sm text-gray-600">Comprehensive program and academic structure management</p>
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
        title="Total Programs"
        :value="stats.totalPrograms"
        color="blue"
        :icon="BookOpenIcon"
        trend="+3 this month"
        @click="activeTab = 'programs'"
        class="cursor-pointer hover:scale-105 transition-transform"
      />
      <StatsCard
        title="Active Intakes"
        :value="stats.activeIntakes"
        color="green"
        :icon="CalendarIcon"
        trend="+2 this month"
        @click="activeTab = 'intakes'"
        class="cursor-pointer hover:scale-105 transition-transform"
      />
      <StatsCard
        title="Enrollments"
        :value="stats.enrollments"
        color="purple"
        :icon="UserGroupIcon"
        trend="+45 this month"
        @click="activeTab = 'enrollments'"
        class="cursor-pointer hover:scale-105 transition-transform"
      />
      <StatsCard
        title="Requirements"
        :value="stats.requirements"
        color="orange"
        :icon="DocumentTextIcon"
        trend="+8 this month"
        @click="activeTab = 'requirements'"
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
        <!-- Programs Tab -->
        <div v-if="activeTab === 'programs'">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-medium text-gray-900">Program Management</h2>
            <div class="flex space-x-3">
              <Button @click="exportPrograms" variant="outline" size="sm">
                <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
                Export
              </Button>
              <Button @click="showCreateProgramModal = true" variant="primary">
                <PlusIcon class="h-4 w-4 mr-2" />
                Create Program
              </Button>
            </div>
          </div>

          <!-- Program Filters -->
          <Card class="mb-6">
            <div class="p-6">
              <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
                <Input
                  v-model="programFilters.search"
                  label="Search"
                  placeholder="Search programs..."
                />
                <Select
                  v-model="programFilters.degree_type"
                  label="Degree Type"
                  :options="degreeTypeOptions"
                  placeholder="All Types"
                />
                <Select
                  v-model="programFilters.study_mode"
                  label="Study Mode"
                  :options="studyModeOptions"
                  placeholder="All Modes"
                />
                <div class="flex items-end gap-2">
                  <Button @click="applyProgramFilters" class="flex-1">
                    Apply Filters
                  </Button>
                  <Button @click="clearProgramFilters" variant="outline" class="flex-1">
                    Clear
                  </Button>
                </div>
              </div>
            </div>
          </Card>

          <!-- Programs Table -->
          <Card>
            <DataTable
              :columns="programColumns"
              :data="filteredPrograms"
              :loading="loadingPrograms"
              :actions="programActions"
            />
          </Card>
        </div>

        <!-- Intakes Tab -->
        <div v-if="activeTab === 'intakes'">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-medium text-gray-900">Program Intakes</h2>
            <div class="flex space-x-3">
              <Button @click="exportIntakes" variant="outline" size="sm">
                <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
                Export
              </Button>
              <Button @click="showCreateIntakeModal = true" variant="primary">
                <PlusIcon class="h-4 w-4 mr-2" />
                Create Intake
              </Button>
            </div>
          </div>

          <!-- Intakes Content -->
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <!-- Intakes List -->
            <div class="lg:col-span-2">
              <Card>
                <DataTable
                  :columns="intakeColumns"
                  :data="intakes"
                  :loading="loadingIntakes"
                  :actions="intakeActions"
                />
              </Card>
            </div>

            <!-- Intake Calendar -->
            <div>
              <Card>
                <div class="p-6">
                  <h3 class="text-lg font-medium text-gray-900 mb-4">Upcoming Intakes</h3>
                  <div class="space-y-3">
                    <div v-for="intake in upcomingIntakes" :key="intake.id" class="border border-gray-200 rounded-lg p-3">
                      <div class="flex items-center justify-between">
                        <div>
                          <p class="text-sm font-medium text-gray-900">{{ intake.program }}</p>
                          <p class="text-xs text-gray-500">{{ intake.name }}</p>
                        </div>
                        <div class="text-right">
                          <p class="text-sm font-medium text-gray-900">{{ intake.start_date }}</p>
                          <p class="text-xs text-gray-500">{{ intake.applications }} applications</p>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </Card>
            </div>
          </div>
        </div>

        <!-- Requirements Tab -->
        <div v-if="activeTab === 'requirements'">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-medium text-gray-900">Program Requirements</h2>
            <div class="flex space-x-3">
              <Button @click="exportRequirements" variant="outline" size="sm">
                <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
                Export
              </Button>
              <Button @click="showCreateRequirementModal = true" variant="primary">
                <PlusIcon class="h-4 w-4 mr-2" />
                Add Requirement
              </Button>
            </div>
          </div>

          <!-- Requirements Content -->
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <!-- Requirements List -->
            <div class="lg:col-span-2">
              <Card>
                <DataTable
                  :columns="requirementColumns"
                  :data="requirements"
                  :loading="loadingRequirements"
                  :actions="requirementActions"
                />
              </Card>
            </div>

            <!-- Requirement Categories -->
            <div>
              <Card>
                <div class="p-6">
                  <h3 class="text-lg font-medium text-gray-900 mb-4">Requirement Categories</h3>
                  <div class="space-y-3">
                    <div class="flex items-center justify-between p-3 bg-blue-50 rounded-lg">
                      <div class="flex items-center space-x-2">
                        <div class="w-3 h-3 bg-blue-500 rounded-full"></div>
                        <span class="text-sm font-medium text-gray-900">Academic</span>
                      </div>
                      <span class="text-sm text-gray-600">{{ stats.academicRequirements }}</span>
                    </div>
                    <div class="flex items-center justify-between p-3 bg-green-50 rounded-lg">
                      <div class="flex items-center space-x-2">
                        <div class="w-3 h-3 bg-green-500 rounded-full"></div>
                        <span class="text-sm font-medium text-gray-900">Documents</span>
                      </div>
                      <span class="text-sm text-gray-600">{{ stats.documentRequirements }}</span>
                    </div>
                    <div class="flex items-center justify-between p-3 bg-purple-50 rounded-lg">
                      <div class="flex items-center space-x-2">
                        <div class="w-3 h-3 bg-purple-500 rounded-full"></div>
                        <span class="text-sm font-medium text-gray-900">Financial</span>
                      </div>
                      <span class="text-sm text-gray-600">{{ stats.financialRequirements }}</span>
                    </div>
                    <div class="flex items-center justify-between p-3 bg-orange-50 rounded-lg">
                      <div class="flex items-center space-x-2">
                        <div class="w-3 h-3 bg-orange-500 rounded-full"></div>
                        <span class="text-sm font-medium text-gray-900">Other</span>
                      </div>
                      <span class="text-sm text-gray-600">{{ stats.otherRequirements }}</span>
                    </div>
                  </div>
                </div>
              </Card>
            </div>
          </div>
        </div>

        <!-- Enrollments Tab -->
        <div v-if="activeTab === 'enrollments'">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-medium text-gray-900">Program Enrollments</h2>
            <div class="flex space-x-3">
              <Button @click="exportEnrollments" variant="outline" size="sm">
                <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
                Export
              </Button>
              <Button @click="showCreateEnrollmentModal = true" variant="primary">
                <PlusIcon class="h-4 w-4 mr-2" />
                Enroll Student
              </Button>
            </div>
          </div>

          <!-- Enrollments Content -->
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <!-- Enrollments List -->
            <div class="lg:col-span-2">
              <Card>
                <DataTable
                  :columns="enrollmentColumns"
                  :data="enrollments"
                  :loading="loadingEnrollments"
                  :actions="enrollmentActions"
                />
              </Card>
            </div>

            <!-- Enrollment Stats -->
            <div class="space-y-6">
              <Card>
                <div class="p-6">
                  <h3 class="text-lg font-medium text-gray-900 mb-4">Enrollment Statistics</h3>
                  <div class="space-y-4">
                    <div class="flex justify-between">
                      <span class="text-sm text-gray-600">Total Enrollments</span>
                      <span class="text-sm font-medium">{{ stats.enrollments }}</span>
                    </div>
                    <div class="flex justify-between">
                      <span class="text-sm text-gray-600">This Month</span>
                      <span class="text-sm font-medium text-green-600">+{{ stats.monthlyEnrollments }}</span>
                    </div>
                    <div class="flex justify-between">
                      <span class="text-sm text-gray-600">Completion Rate</span>
                      <span class="text-sm font-medium">{{ stats.completionRate }}%</span>
                    </div>
                    <div class="flex justify-between">
                      <span class="text-sm text-gray-600">Dropout Rate</span>
                      <span class="text-sm font-medium text-red-600">{{ stats.dropoutRate }}%</span>
                    </div>
                  </div>
                </div>
              </Card>

              <Card>
                <div class="p-6">
                  <h3 class="text-lg font-medium text-gray-900 mb-4">Top Programs</h3>
                  <div class="space-y-3">
                    <div v-for="program in topPrograms" :key="program.id" class="flex items-center justify-between">
                      <div>
                        <p class="text-sm font-medium text-gray-900">{{ program.name }}</p>
                        <p class="text-xs text-gray-500">{{ program.degree_type }}</p>
                      </div>
                      <span class="text-sm font-medium text-gray-900">{{ program.enrollments }}</span>
                    </div>
                  </div>
                </div>
              </Card>
            </div>
          </div>
        </div>

        <!-- Analytics Tab -->
        <div v-if="activeTab === 'analytics'">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-medium text-gray-900">Program Analytics</h2>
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
            <!-- Program Performance -->
            <Card>
              <div class="p-6">
                <h3 class="text-lg font-medium text-gray-900 mb-4">Program Performance</h3>
                <div class="h-64 bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl flex items-center justify-center">
                  <div class="text-center">
                    <ChartBarIcon class="h-12 w-12 text-indigo-400 mx-auto mb-2" />
                    <p class="text-gray-600">Program performance chart would go here</p>
                  </div>
                </div>
              </div>
            </Card>

            <!-- Enrollment Trends -->
            <Card>
              <div class="p-6">
                <h3 class="text-lg font-medium text-gray-900 mb-4">Enrollment Trends</h3>
                <div class="h-64 bg-gradient-to-br from-green-50 to-emerald-50 rounded-xl flex items-center justify-center">
                  <div class="text-center">
                    <ChartBarIcon class="h-12 w-12 text-green-400 mx-auto mb-2" />
                    <p class="text-gray-600">Enrollment trends chart would go here</p>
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

            <!-- Key Metrics -->
            <Card>
              <div class="p-6">
                <h3 class="text-lg font-medium text-gray-900 mb-4">Key Metrics</h3>
                <div class="space-y-4">
                  <div class="flex justify-between items-center">
                    <span class="text-sm text-gray-600">Average Program Duration</span>
                    <div class="flex items-center">
                      <div class="w-32 bg-gray-200 rounded-full h-2 mr-3">
                        <div class="bg-blue-600 h-2 rounded-full" style="width: 75%"></div>
                      </div>
                      <span class="text-sm font-medium">3.2 years</span>
                    </div>
                  </div>
                  <div class="flex justify-between items-center">
                    <span class="text-sm text-gray-600">Student Satisfaction</span>
                    <div class="flex items-center">
                      <div class="w-32 bg-gray-200 rounded-full h-2 mr-3">
                        <div class="bg-green-600 h-2 rounded-full" style="width: 88%"></div>
                      </div>
                      <span class="text-sm font-medium">88%</span>
                    </div>
                  </div>
                  <div class="flex justify-between items-center">
                    <span class="text-sm text-gray-600">Employment Rate</span>
                    <div class="flex items-center">
                      <div class="w-32 bg-gray-200 rounded-full h-2 mr-3">
                        <div class="bg-purple-600 h-2 rounded-full" style="width: 92%"></div>
                      </div>
                      <span class="text-sm font-medium">92%</span>
                    </div>
                  </div>
                </div>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </div>

    <!-- Modals -->
    <CreateProgramModal
      :show="showCreateProgramModal"
      :editing-program="editingProgram"
      :submitting="submittingProgram"
      @close="closeProgramModal"
      @submit="handleProgramSubmit"
    />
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
import CreateProgramModal from '@/components/programs/CreateProgramModal.vue'
import {
  ArrowPathIcon,
  PlusIcon,
  CheckCircleIcon,
  BookOpenIcon,
  CalendarIcon,
  UserGroupIcon,
  DocumentTextIcon,
  ArrowDownTrayIcon,
  ChartBarIcon,
  CircleStackIcon
} from '@heroicons/vue/24/outline'

const router = useRouter()

// State
const activeTab = ref('programs')
const successMessage = ref('')
const loadingPrograms = ref(false)
const loadingIntakes = ref(false)
const loadingRequirements = ref(false)
const loadingEnrollments = ref(false)

// Modal states
const showCreateProgramModal = ref(false)
const showCreateIntakeModal = ref(false)
const showCreateRequirementModal = ref(false)
const showCreateEnrollmentModal = ref(false)
const showQuickActionModal = ref(false)

// Form submission states
const submittingProgram = ref(false)
const editingProgram = ref(null)

// Data
const programs = ref([])
const intakes = ref([])
const requirements = ref([])
const enrollments = ref([])

// Stats
const stats = ref({
  totalPrograms: 0,
  activeIntakes: 0,
  enrollments: 0,
  requirements: 0,
  academicRequirements: 0,
  documentRequirements: 0,
  financialRequirements: 0,
  otherRequirements: 0,
  monthlyEnrollments: 0,
  completionRate: 0,
  dropoutRate: 0
})

// Options
const degreeTypeOptions = [
  { value: '', label: 'All Types' },
  { value: 'certificate', label: 'Certificate' },
  { value: 'diploma', label: 'Diploma' },
  { value: 'bachelor', label: 'Bachelor' },
  { value: 'master', label: 'Master' },
  { value: 'phd', label: 'PhD' }
]

const studyModeOptions = [
  { value: '', label: 'All Modes' },
  { value: 'full_time', label: 'Full Time' },
  { value: 'part_time', label: 'Part Time' },
  { value: 'online', label: 'Online' },
  { value: 'hybrid', label: 'Hybrid' }
]

// Filters
const programFilters = reactive({
  search: '',
  degree_type: '',
  study_mode: ''
})

// Sample data
const upcomingIntakes = ref([
  { id: 1, program: 'Computer Science', name: 'Fall 2024', start_date: 'Sep 2024', applications: 45 },
  { id: 2, program: 'Business Admin', name: 'Spring 2025', start_date: 'Jan 2025', applications: 32 },
  { id: 3, program: 'Engineering', name: 'Fall 2024', start_date: 'Sep 2024', applications: 28 }
])

const topPrograms = ref([
  { id: 1, name: 'Computer Science', degree_type: 'Bachelor', enrollments: 245 },
  { id: 2, name: 'Business Administration', degree_type: 'Bachelor', enrollments: 189 },
  { id: 3, name: 'Engineering', degree_type: 'Bachelor', enrollments: 156 }
])

// Tabs configuration
const tabs = computed(() => [
  { id: 'programs', name: 'Programs', icon: 'BookOpenIcon', count: programs.value.length },
  { id: 'intakes', name: 'Intakes', icon: 'CalendarIcon', count: intakes.value.length },
  { id: 'requirements', name: 'Requirements', icon: 'DocumentTextIcon', count: requirements.value.length },
  { id: 'enrollments', name: 'Enrollments', icon: 'UserGroupIcon', count: enrollments.value.length },
  { id: 'analytics', name: 'Analytics', icon: 'ChartBarIcon' }
])

// Table columns
const programColumns = [
  { key: 'name', header: 'Program Name' },
  { key: 'code', header: 'Code' },
  { key: 'degree_type', header: 'Degree Type' },
  { key: 'study_mode', header: 'Study Mode' },
  { key: 'duration_years', header: 'Duration' },
  { key: 'is_active', header: 'Status' }
]

const intakeColumns = [
  { key: 'name', header: 'Intake Name' },
  { key: 'program', header: 'Program' },
  { key: 'start_date', header: 'Start Date' },
  { key: 'end_date', header: 'End Date' },
  { key: 'capacity', header: 'Capacity' },
  { key: 'applications', header: 'Applications' }
]

const requirementColumns = [
  { key: 'name', header: 'Requirement Name' },
  { key: 'program', header: 'Program' },
  { key: 'type', header: 'Type' },
  { key: 'is_mandatory', header: 'Mandatory' },
  { key: 'description', header: 'Description' }
]

const enrollmentColumns = [
  { key: 'student', header: 'Student' },
  { key: 'program', header: 'Program' },
  { key: 'intake', header: 'Intake' },
  { key: 'enrollment_date', header: 'Enrollment Date' },
  { key: 'status', header: 'Status' }
]

// Actions
const programActions = (program) => `
  <div class="flex space-x-2">
    <button onclick="viewProgram('${program.id}')" class="text-primary-600 hover:text-primary-900">View</button>
    <button onclick="editProgram('${program.id}')" class="text-indigo-600 hover:text-indigo-900">Edit</button>
    <button onclick="deleteProgram('${program.id}')" class="text-red-600 hover:text-red-900">Delete</button>
  </div>
`

const intakeActions = (intake) => `
  <div class="flex space-x-2">
    <button onclick="viewIntake('${intake.id}')" class="text-primary-600 hover:text-primary-900">View</button>
    <button onclick="editIntake('${intake.id}')" class="text-indigo-600 hover:text-indigo-900">Edit</button>
    <button onclick="deleteIntake('${intake.id}')" class="text-red-600 hover:text-red-900">Delete</button>
  </div>
`

const requirementActions = (requirement) => `
  <div class="flex space-x-2">
    <button onclick="viewRequirement('${requirement.id}')" class="text-primary-600 hover:text-primary-900">View</button>
    <button onclick="editRequirement('${requirement.id}')" class="text-indigo-600 hover:text-indigo-900">Edit</button>
    <button onclick="deleteRequirement('${requirement.id}')" class="text-red-600 hover:text-red-900">Delete</button>
  </div>
`

const enrollmentActions = (enrollment) => `
  <div class="flex space-x-2">
    <button onclick="viewEnrollment('${enrollment.id}')" class="text-primary-600 hover:text-primary-900">View</button>
    <button onclick="editEnrollment('${enrollment.id}')" class="text-indigo-600 hover:text-indigo-900">Edit</button>
    <button onclick="deleteEnrollment('${enrollment.id}')" class="text-red-600 hover:text-red-900">Delete</button>
  </div>
`

// Computed
const filteredPrograms = computed(() => {
  let filtered = [...programs.value]
  
  if (programFilters.search) {
    const search = programFilters.search.toLowerCase()
    filtered = filtered.filter(program => 
      program.name.toLowerCase().includes(search) ||
      program.code.toLowerCase().includes(search)
    )
  }
  
  if (programFilters.degree_type) {
    filtered = filtered.filter(program => program.degree_type === programFilters.degree_type)
  }
  
  if (programFilters.study_mode) {
    filtered = filtered.filter(program => program.study_mode === programFilters.study_mode)
  }
  
  return filtered
})

// Functions
const fetchPrograms = async () => {
  loadingPrograms.value = true
  try {
    const response = await api.get('/admissions/programs/')
    programs.value = response.data.results || response.data || []
    stats.value.totalPrograms = programs.value.length
  } catch (error) {
    console.error('Error fetching programs:', error)
  } finally {
    loadingPrograms.value = false
  }
}

const fetchIntakes = async () => {
  loadingIntakes.value = true
  try {
    const response = await api.get('/admissions/program-intakes/')
    intakes.value = response.data.results || response.data || []
    stats.value.activeIntakes = intakes.value.filter(i => i.is_active).length
  } catch (error) {
    console.error('Error fetching intakes:', error)
  } finally {
    loadingIntakes.value = false
  }
}

const fetchRequirements = async () => {
  loadingRequirements.value = true
  try {
    const response = await api.get('/admissions/program-requirements/')
    requirements.value = response.data.results || response.data || []
    stats.value.requirements = requirements.value.length
    stats.value.academicRequirements = requirements.value.filter(r => r.type === 'academic').length
    stats.value.documentRequirements = requirements.value.filter(r => r.type === 'document').length
    stats.value.financialRequirements = requirements.value.filter(r => r.type === 'financial').length
    stats.value.otherRequirements = requirements.value.filter(r => r.type === 'other').length
  } catch (error) {
    console.error('Error fetching requirements:', error)
  } finally {
    loadingRequirements.value = false
  }
}

const fetchEnrollments = async () => {
  loadingEnrollments.value = true
  try {
    const response = await api.get('/admissions/program-enrollments/')
    enrollments.value = response.data.results || response.data || []
    stats.value.enrollments = enrollments.value.length
  } catch (error) {
    console.error('Error fetching enrollments:', error)
  } finally {
    loadingEnrollments.value = false
  }
}

const refreshAllData = () => {
  fetchPrograms()
  fetchIntakes()
  fetchRequirements()
  fetchEnrollments()
}

const applyProgramFilters = () => {
  // Filters are applied automatically via computed property
}

const clearProgramFilters = () => {
  programFilters.search = ''
  programFilters.degree_type = ''
  programFilters.study_mode = ''
}

// Export functions
const exportPrograms = () => console.log('Exporting programs...')
const exportIntakes = () => console.log('Exporting intakes...')
const exportRequirements = () => console.log('Exporting requirements...')
const exportEnrollments = () => console.log('Exporting enrollments...')

// Analytics functions
const generateAnalyticsReport = () => console.log('Generating analytics report...')
const refreshAnalytics = () => console.log('Refreshing analytics...')

// Program creation functions
const closeProgramModal = () => {
  showCreateProgramModal.value = false
  editingProgram.value = null
}

const handleProgramSubmit = async (programData) => {
  submittingProgram.value = true
  try {
    // Prepare the data for the API
    const apiData = {
      ...programData,
      university_id: programData.university, // Map university to university_id
      // Remove fields that are not in the Program model
      credits: undefined,
      department: undefined,
      minimum_gpa: undefined,
      minimum_english_score: undefined,
      minimum_math_score: undefined,
      minimum_science_score: undefined,
      is_featured: undefined,
      application_deadline: undefined,
      start_date: undefined
    }
    
    if (editingProgram.value) {
      // Update existing program
      await api.put(`/admissions/programs/${editingProgram.value.id}/`, apiData)
      successMessage.value = 'Program updated successfully!'
    } else {
      // Create new program
      await api.post('/admissions/programs/', apiData)
      successMessage.value = 'Program created successfully!'
    }
    
    setTimeout(() => { successMessage.value = '' }, 3000)
    closeProgramModal()
    fetchPrograms()
  } catch (error) {
    console.error('Error saving program:', error)
    console.error('Error response:', error.response?.data)
    // Handle error - could show error message
  } finally {
    submittingProgram.value = false
  }
}

const editProgram = (programId) => {
  const program = programs.value.find(p => p.id === programId)
  if (program) {
    editingProgram.value = program
    showCreateProgramModal.value = true
  }
}

// Global functions for actions
window.viewProgram = (id) => console.log('View program:', id)
window.editProgram = (id) => editProgram(id)
window.deleteProgram = (id) => console.log('Delete program:', id)
window.viewIntake = (id) => console.log('View intake:', id)
window.editIntake = (id) => console.log('Edit intake:', id)
window.deleteIntake = (id) => console.log('Delete intake:', id)
window.viewRequirement = (id) => console.log('View requirement:', id)
window.editRequirement = (id) => console.log('Edit requirement:', id)
window.deleteRequirement = (id) => console.log('Delete requirement:', id)
window.viewEnrollment = (id) => console.log('View enrollment:', id)
window.editEnrollment = (id) => console.log('Edit enrollment:', id)
window.deleteEnrollment = (id) => console.log('Delete enrollment:', id)

onMounted(() => {
  fetchPrograms()
  fetchIntakes()
  fetchRequirements()
  fetchEnrollments()
})
</script>
