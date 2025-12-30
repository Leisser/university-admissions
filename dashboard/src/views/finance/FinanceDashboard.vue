<template>
  <div class="finance-dashboard">
    <!-- Dashboard Header -->
    <div class="dashboard-header">
      <h1>Financial Dashboard</h1>
      <p>Comprehensive financial overview and management</p>
    </div>

    <!-- Financial Metrics -->
    <div class="metrics-grid">
      <div class="metric-card" v-for="metric in financialMetrics" :key="metric.title">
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
          <h3>Revenue Trends</h3>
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
          <h3>Payment Methods Distribution</h3>
          <el-select v-model="paymentPeriod" size="small">
            <el-option label="This Month" value="current" />
            <el-option label="Last Month" value="previous" />
            <el-option label="This Year" value="year" />
          </el-select>
        </div>
        <div class="chart-content">
          <canvas ref="paymentMethodsChart"></canvas>
        </div>
      </div>
    </div>

    <!-- Financial Tables -->
    <div class="tables-section">
      <!-- Recent Payments -->
      <div class="table-card">
        <div class="table-header">
          <h3>Recent Payments</h3>
          <el-button type="primary" size="small" @click="viewAllPayments">
            View All
          </el-button>
        </div>
        <el-table :data="recentPayments" style="width: 100%">
          <el-table-column prop="payment_number" label="Payment #" width="120" />
          <el-table-column prop="student_name" label="Student" />
          <el-table-column prop="amount" label="Amount" width="120">
            <template #default="scope">
              UGX {{ formatCurrency(scope.row.amount) }}
            </template>
          </el-table-column>
          <el-table-column prop="payment_method" label="Method" width="120">
            <template #default="scope">
              <el-tag size="small">{{ scope.row.payment_method }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="Status" width="100">
            <template #default="scope">
              <el-tag :type="getPaymentStatusType(scope.row.status)" size="small">
                {{ scope.row.status }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="payment_date" label="Date" width="120" />
          <el-table-column label="Actions" width="120">
            <template #default="scope">
              <el-button size="small" @click="viewPayment(scope.row)">
                View
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- Outstanding Invoices -->
      <div class="table-card">
        <div class="table-header">
          <h3>Outstanding Invoices</h3>
          <el-button type="primary" size="small" @click="viewAllInvoices">
            View All
          </el-button>
        </div>
        <el-table :data="outstandingInvoices" style="width: 100%">
          <el-table-column prop="invoice_number" label="Invoice #" width="120" />
          <el-table-column prop="student_name" label="Student" />
          <el-table-column prop="total_amount" label="Total" width="120">
            <template #default="scope">
              UGX {{ formatCurrency(scope.row.total_amount) }}
            </template>
          </el-table-column>
          <el-table-column prop="paid_amount" label="Paid" width="120">
            <template #default="scope">
              UGX {{ formatCurrency(scope.row.paid_amount) }}
            </template>
          </el-table-column>
          <el-table-column prop="balance_amount" label="Balance" width="120">
            <template #default="scope">
              <span :class="scope.row.balance_amount > 0 ? 'text-danger' : 'text-success'">
                UGX {{ formatCurrency(scope.row.balance_amount) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="due_date" label="Due Date" width="120" />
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

    <!-- Financial Aid Section -->
    <div class="financial-aid-section">
      <div class="section-header">
        <h3>Financial Aid Overview</h3>
        <el-button type="primary" @click="manageFinancialAid">
          Manage Financial Aid
        </el-button>
      </div>
      <div class="aid-grid">
        <div class="aid-card" v-for="aid in financialAidSummary" :key="aid.type">
          <div class="aid-icon" :class="aid.color">
            <el-icon size="24">
              <component :is="aid.icon" />
            </el-icon>
          </div>
          <div class="aid-content">
            <div class="aid-value">{{ aid.value }}</div>
            <div class="aid-title">{{ aid.title }}</div>
            <div class="aid-description">{{ aid.description }}</div>
          </div>
        </div>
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
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Money, ArrowUp, ArrowDown, CreditCard, Document,
  Trophy, User, Plus, Edit, View, Bell, Check, Clock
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
const paymentPeriod = ref('current')
const revenueChart = ref(null)
const paymentMethodsChart = ref(null)

// Mock data - in real app, this would come from API
const financialMetrics = ref([
  {
    title: 'Total Revenue',
    value: 'UGX 125.4M',
    change: '+18%',
    changeType: 'positive',
    changeIcon: ArrowUp,
    icon: Money,
    color: 'success'
  },
  {
    title: 'Outstanding Fees',
    value: 'UGX 28.7M',
    change: '-12%',
    changeType: 'negative',
    changeIcon: ArrowDown,
    icon: Clock,
    color: 'warning'
  },
  {
    title: 'Active Invoices',
    value: '342',
    change: '+5%',
    changeType: 'positive',
    changeIcon: ArrowUp,
    icon: Document,
    color: 'primary'
  },
  {
    title: 'Payment Success Rate',
    value: '94.2%',
    change: '+2%',
    changeType: 'positive',
    changeIcon: ArrowUp,
    icon: Check,
    color: 'info'
  }
])

const recentPayments = ref([
  {
    id: 1,
    payment_number: 'PAY-2024-001',
    student_name: 'John Doe',
    amount: 2500000,
    payment_method: 'bank_transfer',
    status: 'completed',
    payment_date: '2024-01-15'
  },
  {
    id: 2,
    payment_number: 'PAY-2024-002',
    student_name: 'Jane Smith',
    amount: 1800000,
    payment_method: 'mobile_money',
    status: 'completed',
    payment_date: '2024-01-14'
  },
  {
    id: 3,
    payment_number: 'PAY-2024-003',
    student_name: 'Mike Johnson',
    amount: 3200000,
    payment_method: 'credit_card',
    status: 'processing',
    payment_date: '2024-01-13'
  }
])

const outstandingInvoices = ref([
  {
    id: 1,
    invoice_number: 'INV-2024-001',
    student_name: 'Alice Brown',
    total_amount: 5000000,
    paid_amount: 2500000,
    balance_amount: 2500000,
    due_date: '2024-01-20'
  },
  {
    id: 2,
    invoice_number: 'INV-2024-002',
    student_name: 'Bob Wilson',
    total_amount: 3600000,
    paid_amount: 3600000,
    balance_amount: 0,
    due_date: '2024-01-25'
  }
])

const financialAidSummary = ref([
  {
    type: 'scholarships',
    title: 'Active Scholarships',
    value: '45',
    description: 'Students receiving scholarships',
    icon: Trophy,
    color: 'success'
  },
  {
    type: 'loans',
    title: 'Active Loans',
    value: '23',
    description: 'Students with active loans',
    icon: CreditCard,
    color: 'warning'
  },
  {
    type: 'grants',
    title: 'Grants Disbursed',
    value: 'UGX 12.5M',
    description: 'Total grants this semester',
    icon: Money,
    color: 'primary'
  },
  {
    type: 'work_study',
    title: 'Work Study',
    value: '18',
    description: 'Students in work study program',
    icon: User,
    color: 'info'
  }
])

const quickActions = ref([
  {
    name: 'create_invoice',
    title: 'Create Invoice',
    description: 'Generate a new invoice for a student',
    icon: Document,
    color: 'primary'
  },
  {
    name: 'process_payment',
    title: 'Process Payment',
    description: 'Record a new payment transaction',
    icon: Money,
    color: 'success'
  },
  {
    name: 'manage_financial_aid',
    title: 'Financial Aid',
    description: 'Manage scholarships and loans',
    icon: Trophy,
    color: 'warning'
  },
  {
    name: 'generate_report',
    title: 'Generate Report',
    description: 'Create financial reports',
    icon: Document,
    color: 'info'
  }
])

// Methods
const formatCurrency = (amount) => {
  return new Intl.NumberFormat('en-UG').format(amount)
}

const getPaymentStatusType = (status) => {
  const statusTypes = {
    'pending': 'warning',
    'processing': 'primary',
    'completed': 'success',
    'failed': 'danger',
    'cancelled': 'info'
  }
  return statusTypes[status] || 'info'
}

const viewAllPayments = () => {
  router.push('/finance/payments')
}

const viewAllInvoices = () => {
  router.push('/finance/invoices')
}

const viewPayment = (payment) => {
  ElMessage.info(`Viewing payment ${payment.payment_number}`)
}

const sendReminder = (invoice) => {
  ElMessage.success(`Reminder sent for invoice ${invoice.invoice_number}`)
}

const manageFinancialAid = () => {
  router.push('/finance/financial-aid')
}

const executeAction = (action) => {
  switch (action.name) {
    case 'create_invoice':
      router.push('/finance/invoices')
      break
    case 'process_payment':
      ElMessage.info('Payment processing feature coming soon')
      break
    case 'manage_financial_aid':
      router.push('/finance/financial-aid')
      break
    case 'generate_report':
      router.push('/finance/reports')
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
          data: [45000000, 52000000, 48000000, 55000000, 58000000, 62000000],
          borderColor: '#8B0000',
          backgroundColor: 'rgba(139, 0, 0, 0.1)',
          tension: 0.4,
          fill: true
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

  // Payment Methods Chart
  if (paymentMethodsChart.value) {
    const ctx = paymentMethodsChart.value.getContext('2d')
    new ChartJS(ctx, {
      type: 'doughnut',
      data: {
        labels: ['Bank Transfer', 'Mobile Money', 'Credit Card', 'Cash'],
        datasets: [{
          data: [45, 30, 15, 10],
          backgroundColor: [
            '#8B0000',
            '#DC143C',
            '#FF6B6B',
            '#FF8E8E'
          ],
          borderWidth: 0
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'bottom'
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
.finance-dashboard {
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

.metric-icon.info {
  background: linear-gradient(135deg, #17a2b8 0%, #6f42c1 100%);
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

.financial-aid-section {
  margin-bottom: 40px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h3 {
  margin: 0;
  color: #2c3e50;
  font-size: 1.5rem;
  font-weight: 600;
}

.aid-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.aid-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 15px;
  transition: transform 0.3s ease;
}

.aid-card:hover {
  transform: translateY(-5px);
}

.aid-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.aid-icon.primary {
  background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
}

.aid-icon.success {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
}

.aid-icon.warning {
  background: linear-gradient(135deg, #ffc107 0%, #fd7e14 100%);
}

.aid-icon.info {
  background: linear-gradient(135deg, #17a2b8 0%, #6f42c1 100%);
}

.aid-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 5px;
}

.aid-title {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 5px;
}

.aid-description {
  color: #999;
  font-size: 0.8rem;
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

.text-danger {
  color: #dc3545;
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
  
  .aid-grid {
    grid-template-columns: 1fr;
  }
  
  .actions-grid {
    grid-template-columns: 1fr;
  }
}
</style>
