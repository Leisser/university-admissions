<template>
  <div class="student-finance">
    <!-- Page Header -->
    <div class="page-header">
      <h1>Financial Portal</h1>
      <p>Manage your payments, view invoices, and track your financial status</p>
    </div>

    <!-- Financial Summary -->
    <div class="financial-summary">
      <div class="summary-card" v-for="summary in financialSummary" :key="summary.title">
        <div class="summary-icon" :class="summary.color">
          <el-icon size="24">
            <component :is="summary.icon" />
          </el-icon>
        </div>
        <div class="summary-content">
          <div class="summary-value">{{ summary.value }}</div>
          <div class="summary-title">{{ summary.title }}</div>
          <div class="summary-subtitle">{{ summary.subtitle }}</div>
        </div>
      </div>
    </div>

    <!-- Payment Actions -->
    <div class="payment-actions">
      <h3>Quick Actions</h3>
      <div class="actions-grid">
        <div class="action-card" @click="makePayment">
          <div class="action-icon primary">
            <el-icon size="24"><Money /></el-icon>
          </div>
          <div class="action-content">
            <h4>Make Payment</h4>
            <p>Pay your outstanding fees</p>
          </div>
        </div>
        
        <div class="action-card" @click="viewPaymentHistory">
          <div class="action-icon success">
            <el-icon size="24"><Document /></el-icon>
          </div>
          <div class="action-content">
            <h4>Payment History</h4>
            <p>View all your payments</p>
          </div>
        </div>
        
        <div class="action-card" @click="downloadReceipt">
          <div class="action-icon warning">
            <el-icon size="24"><Download /></el-icon>
          </div>
          <div class="action-content">
            <h4>Download Receipt</h4>
            <p>Get payment receipts</p>
          </div>
        </div>
        
        <div class="action-card" @click="applyFinancialAid">
          <div class="action-icon info">
            <el-icon size="24"><Trophy /></el-icon>
          </div>
          <div class="action-content">
            <h4>Financial Aid</h4>
            <p>Apply for scholarships</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Outstanding Invoices -->
    <div class="invoices-section">
      <div class="section-header">
        <h3>Outstanding Invoices</h3>
        <el-button type="primary" size="small" @click="viewAllInvoices">
          View All
        </el-button>
      </div>
      
      <div class="invoices-list">
        <div class="invoice-card" v-for="invoice in outstandingInvoices" :key="invoice.id">
          <div class="invoice-header">
            <div class="invoice-info">
              <h4>{{ invoice.invoice_number }}</h4>
              <p>{{ invoice.description }}</p>
            </div>
            <div class="invoice-amount">
              <div class="amount-due">UGX {{ formatCurrency(invoice.amount_due) }}</div>
              <div class="due-date" :class="getDueDateClass(invoice.due_date)">
                Due: {{ formatDate(invoice.due_date) }}
              </div>
            </div>
          </div>
          
          <div class="invoice-actions">
            <el-button size="small" type="primary" @click="payInvoice(invoice)">
              Pay Now
            </el-button>
            <el-button size="small" @click="viewInvoiceDetails(invoice)">
              View Details
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Payments -->
    <div class="payments-section">
      <div class="section-header">
        <h3>Recent Payments</h3>
        <el-button type="primary" size="small" @click="viewAllPayments">
          View All
        </el-button>
      </div>
      
      <el-table :data="recentPayments" style="width: 100%">
        <el-table-column prop="payment_number" label="Payment #" width="120" />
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
            <el-button size="small" @click="downloadReceipt(scope.row)">
              Receipt
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- Financial Aid Status -->
    <div class="financial-aid-section" v-if="financialAid.length > 0">
      <h3>Financial Aid Status</h3>
      <div class="aid-list">
        <div class="aid-card" v-for="aid in financialAid" :key="aid.id">
          <div class="aid-info">
            <h4>{{ aid.name }}</h4>
            <p>{{ aid.description }}</p>
            <div class="aid-amount">UGX {{ formatCurrency(aid.amount) }}</div>
          </div>
          <div class="aid-status">
            <el-tag :type="getAidStatusType(aid.status)" size="large">
              {{ aid.status }}
            </el-tag>
          </div>
        </div>
      </div>
    </div>

    <!-- Payment Methods -->
    <div class="payment-methods-section">
      <h3>Available Payment Methods</h3>
      <div class="payment-methods-grid">
        <div class="payment-method" v-for="method in paymentMethods" :key="method.name">
          <div class="method-icon">
            <el-icon size="32">
              <component :is="method.icon" />
            </el-icon>
          </div>
          <div class="method-info">
            <h4>{{ method.name }}</h4>
            <p>{{ method.description }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Money, Document, Download, Trophy, CreditCard, Phone, Wallet
} from '@element-plus/icons-vue'

const router = useRouter()

// State
const financialSummary = ref([
  {
    title: 'Outstanding Balance',
    value: 'UGX 2,500,000',
    subtitle: 'Due by Jan 30, 2024',
    icon: Money,
    color: 'warning'
  },
  {
    title: 'Total Paid This Semester',
    value: 'UGX 1,800,000',
    subtitle: '3 payments made',
    icon: Document,
    color: 'success'
  },
  {
    title: 'Financial Aid',
    value: 'UGX 500,000',
    subtitle: 'Merit Scholarship',
    icon: Trophy,
    color: 'primary'
  },
  {
    title: 'Next Payment Due',
    value: 'Jan 30, 2024',
    subtitle: 'Semester fees',
    icon: Document,
    color: 'info'
  }
])

const outstandingInvoices = ref([
  {
    id: 1,
    invoice_number: 'INV-2024-001',
    description: 'Semester 2 Tuition Fees',
    amount_due: 2500000,
    due_date: '2024-01-30'
  },
  {
    id: 2,
    invoice_number: 'INV-2024-002',
    description: 'Library Fees',
    amount_due: 50000,
    due_date: '2024-02-15'
  }
])

const recentPayments = ref([
  {
    id: 1,
    payment_number: 'PAY-2024-001',
    amount: 800000,
    payment_method: 'bank_transfer',
    status: 'completed',
    payment_date: '2024-01-15'
  },
  {
    id: 2,
    payment_number: 'PAY-2024-002',
    amount: 500000,
    payment_method: 'mobile_money',
    status: 'completed',
    payment_date: '2024-01-10'
  },
  {
    id: 3,
    payment_number: 'PAY-2024-003',
    amount: 500000,
    payment_method: 'credit_card',
    status: 'completed',
    payment_date: '2024-01-05'
  }
])

const financialAid = ref([
  {
    id: 1,
    name: 'Merit Scholarship',
    description: 'Academic excellence scholarship',
    amount: 500000,
    status: 'active'
  },
  {
    id: 2,
    name: 'Need-based Grant',
    description: 'Financial assistance grant',
    amount: 300000,
    status: 'pending'
  }
])

const paymentMethods = ref([
  {
    name: 'Bank Transfer',
    description: 'Direct bank transfer',
    icon: Wallet
  },
  {
    name: 'Mobile Money',
    description: 'MTN, Airtel, or other mobile money',
    icon: Phone
  },
  {
    name: 'Credit Card',
    description: 'Visa, Mastercard accepted',
    icon: CreditCard
  }
])

// Methods
const formatCurrency = (amount) => {
  return new Intl.NumberFormat('en-UG').format(amount)
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

const getDueDateClass = (dueDate) => {
  const today = new Date()
  const due = new Date(dueDate)
  const diffTime = due - today
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
  
  if (diffDays < 0) return 'overdue'
  if (diffDays <= 7) return 'due-soon'
  return 'normal'
}

const getPaymentStatusType = (status) => {
  const statusTypes = {
    'completed': 'success',
    'pending': 'warning',
    'failed': 'danger',
    'processing': 'primary'
  }
  return statusTypes[status] || 'info'
}

const getAidStatusType = (status) => {
  const statusTypes = {
    'active': 'success',
    'pending': 'warning',
    'approved': 'success',
    'rejected': 'danger'
  }
  return statusTypes[status] || 'info'
}

const makePayment = () => {
  ElMessage.info('Payment processing feature coming soon')
}

const viewPaymentHistory = () => {
  ElMessage.info('Payment history feature coming soon')
}

const downloadReceipt = (payment) => {
  ElMessage.success(`Downloading receipt for ${payment?.payment_number || 'payment'}`)
}

const applyFinancialAid = () => {
  ElMessage.info('Financial aid application feature coming soon')
}

const viewAllInvoices = () => {
  ElMessage.info('View all invoices feature coming soon')
}

const viewAllPayments = () => {
  ElMessage.info('View all payments feature coming soon')
}

const payInvoice = (invoice) => {
  ElMessage.info(`Processing payment for ${invoice.invoice_number}`)
}

const viewInvoiceDetails = (invoice) => {
  ElMessage.info(`Viewing details for ${invoice.invoice_number}`)
}
</script>

<style scoped>
.student-finance {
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

.financial-summary {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.summary-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 15px;
  transition: transform 0.3s ease;
}

.summary-card:hover {
  transform: translateY(-5px);
}

.summary-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.summary-icon.primary {
  background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
}

.summary-icon.success {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
}

.summary-icon.warning {
  background: linear-gradient(135deg, #ffc107 0%, #fd7e14 100%);
}

.summary-icon.info {
  background: linear-gradient(135deg, #17a2b8 0%, #6f42c1 100%);
}

.summary-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 5px;
}

.summary-title {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 5px;
}

.summary-subtitle {
  color: #999;
  font-size: 0.8rem;
}

.payment-actions {
  margin-bottom: 40px;
}

.payment-actions h3 {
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

.action-content h4 {
  margin: 0 0 5px 0;
  color: #2c3e50;
  font-size: 1rem;
  font-weight: 600;
}

.action-content p {
  margin: 0;
  color: #666;
  font-size: 0.9rem;
}

.invoices-section,
.payments-section,
.financial-aid-section,
.payment-methods-section {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  margin-bottom: 30px;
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
  font-size: 1.2rem;
  font-weight: 600;
}

.invoices-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.invoice-card {
  border: 1px solid #e9ecef;
  border-radius: 8px;
  padding: 20px;
  transition: all 0.3s ease;
}

.invoice-card:hover {
  border-color: #8B0000;
  box-shadow: 0 2px 8px rgba(139, 0, 0, 0.1);
}

.invoice-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
}

.invoice-info h4 {
  margin: 0 0 5px 0;
  color: #2c3e50;
  font-size: 1.1rem;
}

.invoice-info p {
  margin: 0;
  color: #666;
  font-size: 0.9rem;
}

.amount-due {
  font-size: 1.2rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 5px;
}

.due-date {
  font-size: 0.9rem;
  font-weight: 500;
}

.due-date.overdue {
  color: #dc3545;
}

.due-date.due-soon {
  color: #ffc107;
}

.due-date.normal {
  color: #28a745;
}

.invoice-actions {
  display: flex;
  gap: 10px;
}

.aid-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.aid-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.aid-card:hover {
  border-color: #8B0000;
  box-shadow: 0 2px 8px rgba(139, 0, 0, 0.1);
}

.aid-info h4 {
  margin: 0 0 5px 0;
  color: #2c3e50;
  font-size: 1.1rem;
}

.aid-info p {
  margin: 0 0 5px 0;
  color: #666;
  font-size: 0.9rem;
}

.aid-amount {
  font-size: 1.1rem;
  font-weight: 700;
  color: #8B0000;
}

.payment-methods-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.payment-method {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 20px;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.payment-method:hover {
  border-color: #8B0000;
  box-shadow: 0 2px 8px rgba(139, 0, 0, 0.1);
}

.method-icon {
  color: #8B0000;
  margin-bottom: 15px;
}

.method-info h4 {
  margin: 0 0 10px 0;
  color: #2c3e50;
  font-size: 1rem;
}

.method-info p {
  margin: 0;
  color: #666;
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .page-header h1 {
    font-size: 2rem;
  }
  
  .financial-summary {
    grid-template-columns: 1fr;
  }
  
  .actions-grid {
    grid-template-columns: 1fr;
  }
  
  .invoice-header {
    flex-direction: column;
    gap: 15px;
  }
  
  .aid-card {
    flex-direction: column;
    gap: 15px;
    text-align: center;
  }
  
  .payment-methods-grid {
    grid-template-columns: 1fr;
  }
}
</style>
