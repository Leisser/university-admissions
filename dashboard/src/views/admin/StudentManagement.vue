<template>
  <div class="student-management">
    <!-- Page Header -->
    <div class="page-header">
      <h1>Student Management</h1>
      <p>Manage student records, enrollment, and academic progress</p>
    </div>

    <!-- Filters and Search -->
    <div class="filters-section">
      <div class="filters-row">
        <div class="search-box">
          <el-input
            v-model="searchQuery"
            placeholder="Search students by name, ID, or email..."
            clearable
            @input="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </div>
        
        <div class="filter-controls">
          <el-select v-model="statusFilter" placeholder="Status" clearable>
            <el-option label="All Statuses" value="" />
            <el-option label="Active" value="active" />
            <el-option label="Inactive" value="inactive" />
            <el-option label="Suspended" value="suspended" />
            <el-option label="Graduated" value="graduated" />
            <el-option label="Withdrawn" value="withdrawn" />
          </el-select>
          
          <el-select v-model="programFilter" placeholder="Program" clearable>
            <el-option label="All Programs" value="" />
            <el-option label="Computer Science" value="computer_science" />
            <el-option label="Business Administration" value="business" />
            <el-option label="Engineering" value="engineering" />
            <el-option label="Medicine" value="medicine" />
          </el-select>
          
          <el-select v-model="yearFilter" placeholder="Year" clearable>
            <el-option label="All Years" value="" />
            <el-option label="Year 1" value="1" />
            <el-option label="Year 2" value="2" />
            <el-option label="Year 3" value="3" />
            <el-option label="Year 4" value="4" />
          </el-select>
        </div>
        
        <div class="action-buttons">
          <el-button type="primary" @click="addStudent">
            <el-icon><Plus /></el-icon>
            Add Student
          </el-button>
          <el-button @click="exportStudents">
            <el-icon><Download /></el-icon>
            Export
          </el-button>
        </div>
      </div>
    </div>

    <!-- Student Statistics -->
    <div class="stats-section">
      <div class="stat-card" v-for="stat in studentStats" :key="stat.title">
        <div class="stat-icon" :class="stat.color">
          <el-icon size="24">
            <component :is="stat.icon" />
          </el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stat.value }}</div>
          <div class="stat-title">{{ stat.title }}</div>
        </div>
      </div>
    </div>

    <!-- Students Table -->
    <div class="table-section">
      <el-table
        :data="filteredStudents"
        style="width: 100%"
        v-loading="loading"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" />
        
        <el-table-column prop="student_id" label="Student ID" width="120" />
        
        <el-table-column prop="full_name" label="Name" min-width="200">
          <template #default="scope">
            <div class="student-info">
              <el-avatar :size="32" :src="scope.row.profile_photo">
                {{ scope.row.initials }}
              </el-avatar>
              <div class="student-details">
                <div class="student-name">{{ scope.row.full_name }}</div>
                <div class="student-email">{{ scope.row.email }}</div>
              </div>
            </div>
          </template>
        </el-table-column>
        
        <el-table-column prop="program" label="Program" width="150" />
        
        <el-table-column prop="current_year" label="Year" width="80" />
        
        <el-table-column prop="status" label="Status" width="120">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" size="small">
              {{ scope.row.status }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column prop="enrollment_date" label="Enrolled" width="120" />
        
        <el-table-column prop="gpa" label="GPA" width="80">
          <template #default="scope">
            <span v-if="scope.row.gpa" class="gpa-value">{{ scope.row.gpa }}</span>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        
        <el-table-column prop="outstanding_fees" label="Outstanding Fees" width="140">
          <template #default="scope">
            <span v-if="scope.row.outstanding_fees > 0" class="text-danger">
              UGX {{ formatCurrency(scope.row.outstanding_fees) }}
            </span>
            <span v-else class="text-success">Paid</span>
          </template>
        </el-table-column>
        
        <el-table-column label="Actions" width="200" fixed="right">
          <template #default="scope">
            <el-button size="small" @click="viewStudent(scope.row)">
              <el-icon><View /></el-icon>
            </el-button>
            <el-button size="small" @click="editStudent(scope.row)">
              <el-icon><Edit /></el-icon>
            </el-button>
            <el-button size="small" @click="viewAcademic(scope.row)">
              <el-icon><Document /></el-icon>
            </el-button>
            <el-button size="small" @click="viewFinance(scope.row)">
              <el-icon><Money /></el-icon>
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- Pagination -->
    <div class="pagination-section">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="totalStudents"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>

    <!-- Student Details Dialog -->
    <el-dialog
      v-model="showStudentDialog"
      :title="selectedStudent ? `Student Details - ${selectedStudent.full_name}` : 'Student Details'"
      width="800px"
    >
      <div v-if="selectedStudent" class="student-details-dialog">
        <div class="student-header">
          <el-avatar :size="80" :src="selectedStudent.profile_photo">
            {{ selectedStudent.initials }}
          </el-avatar>
          <div class="student-info">
            <h3>{{ selectedStudent.full_name }}</h3>
            <p class="student-id">Student ID: {{ selectedStudent.student_id }}</p>
            <p class="student-program">{{ selectedStudent.program }} - Year {{ selectedStudent.current_year }}</p>
          </div>
        </div>
        
        <el-tabs v-model="activeTab">
          <el-tab-pane label="Personal Info" name="personal">
            <div class="info-grid">
              <div class="info-item">
                <label>Email:</label>
                <span>{{ selectedStudent.email }}</span>
              </div>
              <div class="info-item">
                <label>Phone:</label>
                <span>{{ selectedStudent.phone_number || 'Not provided' }}</span>
              </div>
              <div class="info-item">
                <label>Date of Birth:</label>
                <span>{{ selectedStudent.date_of_birth || 'Not provided' }}</span>
              </div>
              <div class="info-item">
                <label>Nationality:</label>
                <span>{{ selectedStudent.nationality || 'Not provided' }}</span>
              </div>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="Academic" name="academic">
            <div class="info-grid">
              <div class="info-item">
                <label>Program:</label>
                <span>{{ selectedStudent.program }}</span>
              </div>
              <div class="info-item">
                <label>Current Year:</label>
                <span>{{ selectedStudent.current_year }}</span>
              </div>
              <div class="info-item">
                <label>GPA:</label>
                <span>{{ selectedStudent.gpa || 'Not available' }}</span>
              </div>
              <div class="info-item">
                <label>Enrollment Date:</label>
                <span>{{ selectedStudent.enrollment_date }}</span>
              </div>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="Financial" name="financial">
            <div class="info-grid">
              <div class="info-item">
                <label>Outstanding Fees:</label>
                <span class="text-danger">UGX {{ formatCurrency(selectedStudent.outstanding_fees) }}</span>
              </div>
              <div class="info-item">
                <label>Last Payment:</label>
                <span>{{ selectedStudent.last_payment_date || 'No payments' }}</span>
              </div>
              <div class="info-item">
                <label>Financial Aid:</label>
                <span>{{ selectedStudent.financial_aid || 'None' }}</span>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Search, Plus, Download, View, Edit, Document, Money,
  UserFilled, User, Trophy, Clock, ArrowUp
} from '@element-plus/icons-vue'

const router = useRouter()

// State
const loading = ref(false)
const searchQuery = ref('')
const statusFilter = ref('')
const programFilter = ref('')
const yearFilter = ref('')
const currentPage = ref(1)
const pageSize = ref(20)
const totalStudents = ref(0)
const selectedStudents = ref([])
const showStudentDialog = ref(false)
const selectedStudent = ref(null)
const activeTab = ref('personal')

// Mock data - in real app, this would come from API
const students = ref([
  {
    id: 1,
    student_id: 'STU001',
    full_name: 'John Doe',
    email: 'john.doe@university.edu',
    phone_number: '+256 700 123 456',
    date_of_birth: '1995-05-15',
    nationality: 'Ugandan',
    profile_photo: null,
    initials: 'JD',
    program: 'Computer Science',
    current_year: 3,
    status: 'active',
    enrollment_date: '2022-09-01',
    gpa: 3.75,
    outstanding_fees: 2500000,
    last_payment_date: '2024-01-10',
    financial_aid: 'Merit Scholarship'
  },
  {
    id: 2,
    student_id: 'STU002',
    full_name: 'Jane Smith',
    email: 'jane.smith@university.edu',
    phone_number: '+256 700 234 567',
    date_of_birth: '1996-08-22',
    nationality: 'Kenyan',
    profile_photo: null,
    initials: 'JS',
    program: 'Business Administration',
    current_year: 2,
    status: 'active',
    enrollment_date: '2023-09-01',
    gpa: 3.85,
    outstanding_fees: 0,
    last_payment_date: '2024-01-15',
    financial_aid: 'None'
  },
  {
    id: 3,
    student_id: 'STU003',
    full_name: 'Mike Johnson',
    email: 'mike.johnson@university.edu',
    phone_number: '+256 700 345 678',
    date_of_birth: '1994-12-10',
    nationality: 'Tanzanian',
    profile_photo: null,
    initials: 'MJ',
    program: 'Engineering',
    current_year: 4,
    status: 'active',
    enrollment_date: '2021-09-01',
    gpa: 3.65,
    outstanding_fees: 5000000,
    last_payment_date: '2023-12-20',
    financial_aid: 'Need-based Grant'
  }
])

const studentStats = ref([
  {
    title: 'Total Students',
    value: '2,847',
    icon: UserFilled,
    color: 'primary'
  },
  {
    title: 'Active Students',
    value: '2,654',
    icon: User,
    color: 'success'
  },
  {
    title: 'Graduated',
    value: '156',
    icon: Trophy,
    color: 'warning'
  },
  {
    title: 'With Outstanding Fees',
    value: '342',
    icon: Clock,
    color: 'danger'
  }
])

// Computed
const filteredStudents = computed(() => {
  let filtered = students.value

  // Search filter
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(student =>
      student.full_name.toLowerCase().includes(query) ||
      student.student_id.toLowerCase().includes(query) ||
      student.email.toLowerCase().includes(query)
    )
  }

  // Status filter
  if (statusFilter.value) {
    filtered = filtered.filter(student => student.status === statusFilter.value)
  }

  // Program filter
  if (programFilter.value) {
    filtered = filtered.filter(student => student.program.toLowerCase().includes(programFilter.value))
  }

  // Year filter
  if (yearFilter.value) {
    filtered = filtered.filter(student => student.current_year.toString() === yearFilter.value)
  }

  totalStudents.value = filtered.length
  return filtered
})

// Methods
const formatCurrency = (amount) => {
  return new Intl.NumberFormat('en-UG').format(amount)
}

const getStatusType = (status) => {
  const statusTypes = {
    'active': 'success',
    'inactive': 'info',
    'suspended': 'warning',
    'graduated': 'primary',
    'withdrawn': 'danger'
  }
  return statusTypes[status] || 'info'
}

const handleSearch = () => {
  // Search is handled by computed property
}

const handleSelectionChange = (selection) => {
  selectedStudents.value = selection
}

const handleSizeChange = (size) => {
  pageSize.value = size
  loadStudents()
}

const handleCurrentChange = (page) => {
  currentPage.value = page
  loadStudents()
}

const addStudent = () => {
  ElMessage.info('Add student feature coming soon')
}

const exportStudents = () => {
  ElMessage.success('Exporting students data...')
}

const viewStudent = (student) => {
  selectedStudent.value = student
  showStudentDialog.value = true
}

const editStudent = (student) => {
  ElMessage.info(`Editing student ${student.full_name}`)
}

const viewAcademic = (student) => {
  ElMessage.info(`Viewing academic records for ${student.full_name}`)
}

const viewFinance = (student) => {
  ElMessage.info(`Viewing financial records for ${student.full_name}`)
}

const loadStudents = async () => {
  loading.value = true
  try {
    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 1000))
    // In real app, fetch students from API
  } catch (error) {
    ElMessage.error('Failed to load students')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadStudents()
})
</script>

<style scoped>
.student-management {
  padding: 20px;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-header h1 {
  color: #2c3e50;
  font-size: 2.5rem;
  font-weight: 700;
  margin: 0 0 10px 0;
}

.page-header p {
  color: #666;
  font-size: 1.1rem;
  margin: 0;
}

.filters-section {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  margin-bottom: 30px;
}

.filters-row {
  display: flex;
  gap: 20px;
  align-items: center;
  flex-wrap: wrap;
}

.search-box {
  flex: 1;
  min-width: 300px;
}

.filter-controls {
  display: flex;
  gap: 15px;
  flex-wrap: wrap;
}

.action-buttons {
  display: flex;
  gap: 10px;
}

.stats-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.stat-icon.primary {
  background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
}

.stat-icon.success {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
}

.stat-icon.warning {
  background: linear-gradient(135deg, #ffc107 0%, #fd7e14 100%);
}

.stat-icon.danger {
  background: linear-gradient(135deg, #dc3545 0%, #e74c3c 100%);
}

.stat-value {
  font-size: 1.8rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 5px;
}

.stat-title {
  color: #666;
  font-size: 0.9rem;
}

.table-section {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  margin-bottom: 30px;
}

.student-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.student-details {
  display: flex;
  flex-direction: column;
}

.student-name {
  font-weight: 600;
  color: #2c3e50;
}

.student-email {
  color: #666;
  font-size: 0.9rem;
}

.gpa-value {
  font-weight: 600;
  color: #2c3e50;
}

.text-danger {
  color: #dc3545;
}

.text-success {
  color: #28a745;
}

.text-muted {
  color: #999;
}

.pagination-section {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

.student-details-dialog .student-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #f0f0f0;
}

.student-info h3 {
  margin: 0 0 10px 0;
  color: #2c3e50;
}

.student-id {
  color: #8B0000;
  font-weight: 600;
  margin: 0 0 5px 0;
}

.student-program {
  color: #666;
  margin: 0;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.info-item label {
  font-weight: 600;
  color: #2c3e50;
  font-size: 0.9rem;
}

.info-item span {
  color: #666;
}

@media (max-width: 768px) {
  .page-header h1 {
    font-size: 2rem;
  }
  
  .filters-row {
    flex-direction: column;
    align-items: stretch;
  }
  
  .search-box {
    min-width: auto;
  }
  
  .filter-controls {
    justify-content: center;
  }
  
  .stats-section {
    grid-template-columns: 1fr;
  }
  
  .info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
