<template>
  <div class="financial-management">
    <div class="page-header">
      <h1>Financial Management</h1>
      <p>Manage financial operations and reporting</p>
    </div>
    
    <div class="management-content">
      <div class="quick-actions">
        <el-button type="primary" @click="createInvoice">Create Invoice</el-button>
        <el-button type="success" @click="processPayment">Process Payment</el-button>
        <el-button type="warning" @click="manageFinancialAid">Financial Aid</el-button>
        <el-button type="info" @click="generateReport">Generate Report</el-button>
      </div>
      
      <div class="financial-overview">
        <h3>Financial Overview</h3>
        <p>Comprehensive financial management features coming soon...</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ElMessage } from 'element-plus'

const createInvoice = () => ElMessage.info('Create invoice feature coming soon')
const processPayment = () => ElMessage.info('Process payment feature coming soon')
const manageFinancialAid = () => ElMessage.info('Financial aid management coming soon')
const generateReport = () => ElMessage.info('Report generation coming soon')
</script>

<style scoped>
.financial-management {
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

.management-content {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.quick-actions {
  display: flex;
  gap: 15px;
  margin-bottom: 30px;
  flex-wrap: wrap;
}

.financial-overview {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.financial-overview h3 {
  color: #2c3e50;
  margin-bottom: 15px;
}
</style>
