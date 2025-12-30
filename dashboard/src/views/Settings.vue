<template>
  <div class="settings-page">
    <div class="page-header">
      <h1>Settings</h1>
      <p>Configure system settings and preferences</p>
    </div>
    
    <div class="settings-content">
      <el-tabs v-model="activeTab">
        <el-tab-pane label="General" name="general">
          <div class="settings-section">
            <h3>University Information</h3>
            <el-form :model="universityForm" label-width="150px">
              <el-form-item label="University Name">
                <el-input v-model="universityForm.name" />
              </el-form-item>
              <el-form-item label="Address">
                <el-input v-model="universityForm.address" type="textarea" />
              </el-form-item>
              <el-form-item label="Phone">
                <el-input v-model="universityForm.phone" />
              </el-form-item>
              <el-form-item label="Email">
                <el-input v-model="universityForm.email" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="updateUniversity">
                  Update University Info
                </el-button>
              </el-form-item>
            </el-form>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="Academic" name="academic">
          <div class="settings-section">
            <h3>Academic Settings</h3>
            <el-form :model="academicForm" label-width="150px">
              <el-form-item label="Academic Year">
                <el-input v-model="academicForm.academic_year" />
              </el-form-item>
              <el-form-item label="Semester">
                <el-select v-model="academicForm.semester" placeholder="Select semester">
                  <el-option label="Semester 1" value="1" />
                  <el-option label="Semester 2" value="2" />
                </el-select>
              </el-form-item>
              <el-form-item label="Grading Scale">
                <el-input-number v-model="academicForm.grading_scale" :min="1" :max="5" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="updateAcademic">
                  Update Academic Settings
                </el-button>
              </el-form-item>
            </el-form>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="Financial" name="financial">
          <div class="settings-section">
            <h3>Financial Settings</h3>
            <el-form :model="financialForm" label-width="150px">
              <el-form-item label="Default Currency">
                <el-select v-model="financialForm.currency" placeholder="Select currency">
                  <el-option label="Ugandan Shilling (UGX)" value="UGX" />
                  <el-option label="US Dollar (USD)" value="USD" />
                  <el-option label="Euro (EUR)" value="EUR" />
                </el-select>
              </el-form-item>
              <el-form-item label="Late Fee Rate (%)">
                <el-input-number v-model="financialForm.late_fee_rate" :min="0" :max="100" />
              </el-form-item>
              <el-form-item label="Payment Grace Period (Days)">
                <el-input-number v-model="financialForm.grace_period" :min="0" :max="365" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="updateFinancial">
                  Update Financial Settings
                </el-button>
              </el-form-item>
            </el-form>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="Notifications" name="notifications">
          <div class="settings-section">
            <h3>Notification Settings</h3>
            <el-form label-width="200px">
              <el-form-item label="Email Notifications">
                <el-switch v-model="notificationSettings.email" />
              </el-form-item>
              <el-form-item label="SMS Notifications">
                <el-switch v-model="notificationSettings.sms" />
              </el-form-item>
              <el-form-item label="Push Notifications">
                <el-switch v-model="notificationSettings.push" />
              </el-form-item>
              <el-form-item label="Application Alerts">
                <el-switch v-model="notificationSettings.applications" />
              </el-form-item>
              <el-form-item label="Payment Reminders">
                <el-switch v-model="notificationSettings.payments" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="updateNotifications">
                  Update Notification Settings
                </el-button>
              </el-form-item>
            </el-form>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="Security" name="security">
          <div class="settings-section">
            <h3>Security Settings</h3>
            <el-form label-width="200px">
              <el-form-item label="Two-Factor Authentication">
                <el-switch v-model="securitySettings.two_factor" />
              </el-form-item>
              <el-form-item label="Session Timeout (Minutes)">
                <el-input-number v-model="securitySettings.session_timeout" :min="5" :max="480" />
              </el-form-item>
              <el-form-item label="Password Expiry (Days)">
                <el-input-number v-model="securitySettings.password_expiry" :min="30" :max="365" />
              </el-form-item>
              <el-form-item label="Login Attempts Limit">
                <el-input-number v-model="securitySettings.login_attempts" :min="3" :max="10" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="updateSecurity">
                  Update Security Settings
                </el-button>
              </el-form-item>
            </el-form>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

// State
const activeTab = ref('general')

const universityForm = ref({
  name: 'Makerere University',
  address: 'P.O. Box 7062, Kampala, Uganda',
  phone: '+256 414 542 000',
  email: 'info@mak.ac.ug'
})

const academicForm = ref({
  academic_year: '2024/2025',
  semester: '1',
  grading_scale: 4
})

const financialForm = ref({
  currency: 'UGX',
  late_fee_rate: 5,
  grace_period: 30
})

const notificationSettings = ref({
  email: true,
  sms: false,
  push: true,
  applications: true,
  payments: true
})

const securitySettings = ref({
  two_factor: false,
  session_timeout: 60,
  password_expiry: 90,
  login_attempts: 5
})

// Methods
const updateUniversity = () => {
  ElMessage.success('University information updated successfully')
}

const updateAcademic = () => {
  ElMessage.success('Academic settings updated successfully')
}

const updateFinancial = () => {
  ElMessage.success('Financial settings updated successfully')
}

const updateNotifications = () => {
  ElMessage.success('Notification settings updated successfully')
}

const updateSecurity = () => {
  ElMessage.success('Security settings updated successfully')
}
</script>

<style scoped>
.settings-page {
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

.settings-content {
  max-width: 800px;
  margin: 0 auto;
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.settings-section {
  padding: 20px 0;
}

.settings-section h3 {
  color: #2c3e50;
  margin-bottom: 20px;
  font-size: 1.2rem;
  border-bottom: 2px solid #8B0000;
  padding-bottom: 10px;
}

@media (max-width: 768px) {
  .page-header h1 {
    font-size: 2rem;
  }
  
  .settings-content {
    padding: 20px;
  }
}
</style>
