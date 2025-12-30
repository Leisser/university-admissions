<template>
  <div class="admin-dashboard">
    <!-- Dashboard Header -->
    <div class="dashboard-header">
      <h1>Admin Dashboard</h1>
      <p>Comprehensive overview of university operations</p>
    </div>

    <!-- Key Metrics -->
    <div class="metrics-grid">
      <div class="metric-card" v-for="metric in keyMetrics" :key="metric.title">
        <div class="metric-icon" :class="metric.color">
          <el-icon size="24">
            <component :is="metric.icon" />
          </el-icon>
        </div>
        <div class="metric-content">
          <div class="metric-value">{{ metric.value }}</div>
          <div class="metric-title">{{ metric.title }}</div>
          <div class="metric-change" :class="metric.changeType">
            <el-icon size="14">
              <component :is="metric.changeIcon" />
            </el-icon>
            {{ metric.change }}
          </div>
        </div>
      </div>
    </div>

    <!-- Charts Section -->
    <div class="charts-section">
      <div class="chart-card">
        <div class="chart-header">
          <h3>Revenue Overview</h3>
          <el-select v-model="revenuePeriod" size="small">
            <el-option label="Last 7 days" value="7d" />
            <el-option label="Last 30 days" value="30d" />
            <el-option label="Last 3 months" value="3m" />
            <el-option label="Last year" value="1y" />
          </el-select>
        </div>
        <div class="chart-content">
          <canvas ref="revenueChart"></canvas>
        </div>
      </div>

      <div class="chart-card">
        <div class="chart-header">
          <h3>Student Enrollment</h3>
          <el-select v-model="enrollmentPeriod" size="small">
            <el-option label="This Year" value="current" />
            <el-option label="Last Year" value="previous" />
            <el-option label="All Time" value="all" />
          </el-select>
        </div>
        <div class="chart-content">
          <canvas ref="enrollmentChart"></canvas>
        </div>
      </div>
    </div>

    <!-- Data Tables Section -->
    <div class="tables-section">
      <!-- Recent Applications -->
      <div class="table-card">
        <div class="table-header">
          <h3>Recent Applications</h3>
          <el-button type="primary" size="small" @click="viewAllApplications">
            View All
          </el-button>
        </div>
        <el-table :data="recentApplications" style="width: 100%">
          <el-table-column prop="application_number" label="Application #" width="120" />
          <el-table-column prop="applicant_name" label="Applicant" />
          <el-table-column prop="program" label="Program" />
          <el-table-column prop="status" label="Status" width="120">
            <template #default="scope">
              <el-tag :type="getStatusType(scope.row.status)" size="small">
                {{ scope.row.status }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="submission_date" label="Submitted" width="120" />
          <el-table-column label="Actions" width="120">
            <template #default="scope">
              <el-button size="small" @click="reviewApplication(scope.row)">
                Review
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- Outstanding Payments -->
      <div class="table-card">
        <div class="table-header">
          <h3>Outstanding Payments</h3>
          <el-button type="primary" size="small" @click="viewAllPayments">
            View All
          </el-button>
        </div>
        <el-table :data="outstandingPayments" style="width: 100%">
          <el-table-column prop="student_name" label="Student" />
          <el-table-column prop="invoice_number" label="Invoice #" width="120" />
          <el-table-column prop="amount" label="Amount" width="120">
            <template #default="scope">
              UGX {{ formatCurrency(scope.row.amount) }}
            </template>
          </el-table-column>
          <el-table-column prop="due_date" label="Due Date" width="120" />
          <el-table-column prop="days_overdue" label="Overdue" width="100">
            <template #default="scope">
              <el-tag v-if="scope.row.days_overdue > 0" type="danger" size="small">
                {{ scope.row.days_overdue }} days
              </el-tag>
              <span v-else class="text-success">On time</span>
            </template>
          </el-table-column>
          <el-table-column label="Actions" width="120">
            <template #default="scope">
              <el-button size="small" @click="sendReminder(scope.row)">
                Remind
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <!-- Quick Actions -->
    <div class="quick-actions-section">
      <h3>Quick Actions</h3>
      <div class="actions-grid">
        <div class="action-card" v-for="action in quickActions" :key="action.name" @click="executeAction(action)">
          <div class="action-icon" :class="action.color">
            <el-icon size="24">
              <component :is="action.icon" />
            </el-icon>
          </div>
          <div class="action-content">
            <div class="action-title">{{ action.title }}</div>
            <div class="action-description">{{ action.description }}</div>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Activity -->
    <div class="activity-section">
      <h3>Recent Activity</h3>
      <div class="activity-list">
        <div class="activity-item" v-for="activity in recentActivity" :key="activity.id">
          <div class="activity-icon" :class="activity.type">
            <el-icon>
              <component :is="activity.icon" />
            </el-icon>
          </div>
          <div class="activity-content">
            <div class="activity-title">{{ activity.title }}</div>
            <div class="activity-description">{{ activity.description }}</div>
            <div class="activity-time">{{ activity.time }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  User, UserFilled, Document, Money, ArrowUp, ArrowDown,
  Plus, Edit, Delete, View, Bell, Check, Clock
} from '@element-plus/icons-vue'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
} from 'chart.js'

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
)

const router = useRouter()

// State
const revenuePeriod = ref('30d')
const enrollmentPeriod = ref('current')
const revenueChart = ref(null)
const enrollmentChart = ref(null)

// Mock data - in real app, this would come from API
const keyMetrics = ref([
  {
    title: 'Total Students',
    value: '2,847',
    change: '+12%',
    changeType: 'positive',
    changeIcon: ArrowUp,
    icon: UserFilled,
    color: 'primary'
  },
  {
    title: 'Active Applications',
    value: '156',
    change: '+8%',
    changeType: 'positive',
    changeIcon: ArrowUp,
    icon: Document,
    color: 'success'
  },
  {
    title: 'Monthly Revenue',
    value: 'UGX 45.2M',
    change: '+15%',
    changeType: 'positive',
    changeIcon: ArrowUp,
    icon: Money,
    color: 'warning'
  },
  {
    title: 'Outstanding Fees',
    value: 'UGX 12.8M',
    change: '-5%',
    changeType: 'negative',
    changeIcon: ArrowDown,
    icon: Clock,
    color: 'danger'
  }
])

const recentApplications = ref([
  {
    id: 1,
    application_number: 'APP-2024-001',
    applicant_name: 'John Doe',
    program: 'Computer Science',
    status: 'under_review',
    submission_date: '2024-01-15'
  },
  {
    id: 2,
    application_number: 'APP-2024-002',
    applicant_name: 'Jane Smith',
    program: 'Business Administration',
    status: 'accepted',
    submission_date: '2024-01-14'
  },
  {
    id: 3,
    application_number: 'APP-2024-003',
    applicant_name: 'Mike Johnson',
    program: 'Engineering',
    status: 'shortlisted',
    submission_date: '2024-01-13'
  }
])

const outstandingPayments = ref([
  {
    id: 1,
    student_name: 'Alice Brown',
    invoice_number: 'INV-2024-001',
    amount: 2500000,
    due_date: '2024-01-10',
    days_overdue: 5
  },
  {
    id: 2,
    student_name: 'Bob Wilson',
    invoice_number: 'INV-2024-002',
    amount: 1800000,
    due_date: '2024-01-20',
    days_overdue: 0
  }
])

const quickActions = ref([
  {
    name: 'create_user',
    title: 'Create User',
    description: 'Add a new user to the system',
    icon: User,
    color: 'primary'
  },
  {
    name: 'create_invoice',
    title: 'Create Invoice',
    description: 'Generate a new invoice for a student',
    icon: Document,
    color: 'success'
  },
  {
    name: 'review_applications',
    title: 'Review Applications',
    description: 'Review pending applications',
    icon: View,
    color: 'warning'
  },
  {
    name: 'generate_report',
    title: 'Generate Report',
    description: 'Create financial or academic reports',
    icon: Document,
    color: 'info'
  }
])

const recentActivity = ref([
  {
    id: 1,
    title: 'New student enrolled',
    description: 'Sarah Johnson enrolled in Computer Science program',
    time: '2 hours ago',
    type: 'success',
    icon: UserFilled
  },
  {
    id: 2,
    title: 'Payment received',
    description: 'UGX 2,500,000 payment from John Doe',
    time: '4 hours ago',
    type: 'success',
    icon: Money
  },
  {
    id: 3,
    title: 'Application reviewed',
    description: 'Mike Johnson\'s application moved to shortlisted',
    time: '6 hours ago',
    type: 'info',
    icon: Document
  },
  {
    id: 4,
    title: 'Invoice generated',
    description: 'New invoice created for Alice Brown',
    time: '8 hours ago',
    type: 'warning',
    icon: Document
  }
])

// Methods
const getStatusType = (status) => {
  const statusTypes = {
    'draft': 'info',
    'submitted': 'warning',
    'under_review': 'primary',
    'shortlisted': 'success',
    'accepted': 'success',
    'rejected': 'danger',
    'waitlisted': 'warning'
  }
  return statusTypes[status] || 'info'
}

const formatCurrency = (amount) => {
  return new Intl.NumberFormat('en-UG').format(amount)
}

const viewAllApplications = () => {
  router.push('/admin/admissions')
}

const viewAllPayments = () => {
  router.push('/finance/payments')
}

const reviewApplication = (application) => {
  ElMessage.info(`Reviewing application ${application.application_number}`)
  // Navigate to application review page
}

const sendReminder = (payment) => {
  ElMessage.success(`Reminder sent to ${payment.student_name}`)
}

const executeAction = (action) => {
  switch (action.name) {
    case 'create_user':
      router.push('/admin/users')
      break
    case 'create_invoice':
      router.push('/finance/invoices')
      break
    case 'review_applications':
      router.push('/admin/admissions')
      break
    case 'generate_report':
      router.push('/admin/reports')
      break
  }
}

const initCharts = async () => {
  await nextTick()
  
  // Revenue Chart
  if (revenueChart.value) {
    const ctx = revenueChart.value.getContext('2d')
    new ChartJS(ctx, {
      type: 'line',
      data: {
        labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
        datasets: [{
          label: 'Revenue (UGX)',
          data: [35000000, 42000000, 38000000, 45000000, 48000000, 52000000],
          borderColor: '#8B0000',
          backgroundColor: 'rgba(139, 0, 0, 0.1)',
          tension: 0.4
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: false
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            ticks: {
              callback: function(value) {
                return 'UGX ' + (value / 1000000) + 'M'
              }
            }
          }
        }
      }
    })
  }

  // Enrollment Chart
  if (enrollmentChart.value) {
    const ctx = enrollmentChart.value.getContext('2d')
    new ChartJS(ctx, {
      type: 'bar',
      data: {
        labels: ['Computer Science', 'Business', 'Engineering', 'Medicine', 'Arts'],
        datasets: [{
          label: 'Students',
          data: [450, 380, 320, 280, 150],
          backgroundColor: [
            '#8B0000',
            '#DC143C',
            '#FF6B6B',
            '#FF8E8E',
            '#FFB3B3'
          ]
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: false
          }
        },
        scales: {
          y: {
            beginAtZero: true
          }
        }
      }
    })
  }
}

onMounted(() => {
  initCharts()
})
</script>

<style scoped>
.admin-dashboard {
  padding: 20px;
}

.dashboard-header {
  text-align: center;
  margin-bottom: 40px;
}

.dashboard-header h1 {
  color: #2c3e50;
  font-size: 2.5rem;
  font-weight: 700;
  margin: 0 0 10px 0;
}

.dashboard-header p {
  color: #666;
  font-size: 1.1rem;
  margin: 0;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.metric-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 15px;
  transition: transform 0.3s ease;
}

.metric-card:hover {
  transform: translateY(-5px);
}

.metric-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.metric-icon.primary {
  background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
}

.metric-icon.success {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
}

.metric-icon.warning {
  background: linear-gradient(135deg, #ffc107 0%, #fd7e14 100%);
}

.metric-icon.danger {
  background: linear-gradient(135deg, #dc3545 0%, #e74c3c 100%);
}

.metric-value {
  font-size: 1.8rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 5px;
}

.metric-title {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 5px;
}

.metric-change {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 0.8rem;
  font-weight: 600;
}

.metric-change.positive {
  color: #28a745;
}

.metric-change.negative {
  color: #dc3545;
}

.charts-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.chart-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.chart-header h3 {
  margin: 0;
  color: #2c3e50;
  font-size: 1.2rem;
  font-weight: 600;
}

.chart-content {
  height: 300px;
  position: relative;
}

.tables-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.table-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.table-header h3 {
  margin: 0;
  color: #2c3e50;
  font-size: 1.2rem;
  font-weight: 600;
}

.quick-actions-section {
  margin-bottom: 40px;
}

.quick-actions-section h3 {
  color: #2c3e50;
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0 0 20px 0;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.action-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 15px rgba(0, 0, 0, 0.15);
}

.action-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.action-icon.primary {
  background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
}

.action-icon.success {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
}

.action-icon.warning {
  background: linear-gradient(135deg, #ffc107 0%, #fd7e14 100%);
}

.action-icon.info {
  background: linear-gradient(135deg, #17a2b8 0%, #6f42c1 100%);
}

.action-title {
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 5px;
}

.action-description {
  color: #666;
  font-size: 0.9rem;
}

.activity-section h3 {
  color: #2c3e50;
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0 0 20px 0;
}

.activity-list {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.activity-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px 0;
  border-bottom: 1px solid #f0f0f0;
}

.activity-item:last-child {
  border-bottom: none;
}

.activity-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.activity-icon.success {
  background-color: #28a745;
}

.activity-icon.info {
  background-color: #17a2b8;
}

.activity-icon.warning {
  background-color: #ffc107;
}

.activity-title {
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 5px;
}

.activity-description {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 5px;
}

.activity-time {
  color: #999;
  font-size: 0.8rem;
}

.text-success {
  color: #28a745;
}

@media (max-width: 768px) {
  .dashboard-header h1 {
    font-size: 2rem;
  }
  
  .metrics-grid {
    grid-template-columns: 1fr;
  }
  
  .charts-section {
    grid-template-columns: 1fr;
  }
  
  .tables-section {
    grid-template-columns: 1fr;
  }
  
  .actions-grid {
    grid-template-columns: 1fr;
  }
}
</style>
