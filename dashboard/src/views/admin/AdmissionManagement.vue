<template>
  <div class="admission-management">
    <div class="page-header">
      <h1>Admission Management</h1>
      <p>Manage student applications and admissions</p>
    </div>
    
    <div class="management-content">
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-value">156</div>
          <div class="stat-label">Pending Applications</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">89</div>
          <div class="stat-label">Accepted</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">23</div>
          <div class="stat-label">Rejected</div>
        </div>
      </div>
      
      <el-table :data="applications" style="width: 100%">
        <el-table-column prop="application_number" label="Application #" />
        <el-table-column prop="applicant_name" label="Applicant" />
        <el-table-column prop="program" label="Program" />
        <el-table-column prop="status" label="Status">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ scope.row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Actions">
          <template #default="scope">
            <el-button size="small" @click="reviewApplication(scope.row)">Review</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

const applications = ref([
  { id: 1, application_number: 'APP-001', applicant_name: 'John Doe', program: 'Computer Science', status: 'pending' },
  { id: 2, application_number: 'APP-002', applicant_name: 'Jane Smith', program: 'Business', status: 'accepted' }
])

const getStatusType = (status) => {
  const types = { pending: 'warning', accepted: 'success', rejected: 'danger' }
  return types[status] || 'info'
}

const reviewApplication = (app) => {
  ElMessage.info(`Reviewing application ${app.application_number}`)
}
</script>

<style scoped>
.admission-management {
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

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
  color: white;
  padding: 20px;
  border-radius: 12px;
  text-align: center;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  margin-bottom: 10px;
}

.stat-label {
  font-size: 0.9rem;
  opacity: 0.9;
}
</style>
