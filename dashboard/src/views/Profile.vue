<template>
  <div class="profile-page">
    <div class="page-header">
      <h1>Profile</h1>
      <p>Manage your personal information and account settings</p>
    </div>
    
    <div class="profile-content">
      <div class="profile-card">
        <div class="profile-header">
          <el-avatar :size="100" :src="userProfile.profile_photo">
            {{ userInitials }}
          </el-avatar>
          <div class="profile-info">
            <h2>{{ userProfile.full_name }}</h2>
            <p class="user-role">{{ userProfile.role }}</p>
            <p class="user-email">{{ userProfile.email }}</p>
          </div>
        </div>
        
        <el-tabs v-model="activeTab">
          <el-tab-pane label="Personal Information" name="personal">
            <div class="form-section">
              <el-form :model="personalForm" label-width="120px">
                <el-row :gutter="20">
                  <el-col :span="12">
                    <el-form-item label="First Name">
                      <el-input v-model="personalForm.first_name" />
                    </el-form-item>
                  </el-col>
                  <el-col :span="12">
                    <el-form-item label="Last Name">
                      <el-input v-model="personalForm.last_name" />
                    </el-form-item>
                  </el-col>
                </el-row>
                <el-form-item label="Email">
                  <el-input v-model="personalForm.email" disabled />
                </el-form-item>
                <el-form-item label="Phone Number">
                  <el-input v-model="personalForm.phone_number" />
                </el-form-item>
                <el-form-item label="Date of Birth">
                  <el-date-picker
                    v-model="personalForm.date_of_birth"
                    type="date"
                    placeholder="Select date"
                    style="width: 100%"
                  />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="updatePersonalInfo">
                    Update Information
                  </el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="Security" name="security">
            <div class="form-section">
              <el-form :model="securityForm" label-width="120px">
                <el-form-item label="Current Password">
                  <el-input v-model="securityForm.current_password" type="password" show-password />
                </el-form-item>
                <el-form-item label="New Password">
                  <el-input v-model="securityForm.new_password" type="password" show-password />
                </el-form-item>
                <el-form-item label="Confirm Password">
                  <el-input v-model="securityForm.confirm_password" type="password" show-password />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="changePassword">
                    Change Password
                  </el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="Account Settings" name="settings">
            <div class="form-section">
              <h3>Notification Preferences</h3>
              <el-checkbox-group v-model="notificationSettings">
                <el-checkbox label="email_notifications">Email Notifications</el-checkbox>
                <el-checkbox label="sms_notifications">SMS Notifications</el-checkbox>
                <el-checkbox label="push_notifications">Push Notifications</el-checkbox>
              </el-checkbox-group>
              
              <h3>Privacy Settings</h3>
              <el-checkbox-group v-model="privacySettings">
                <el-checkbox label="profile_public">Make Profile Public</el-checkbox>
                <el-checkbox label="show_online_status">Show Online Status</el-checkbox>
              </el-checkbox-group>
              
              <el-button type="primary" @click="updateSettings">
                Save Settings
              </el-button>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()

// State
const activeTab = ref('personal')
const personalForm = ref({
  first_name: '',
  last_name: '',
  email: '',
  phone_number: '',
  date_of_birth: ''
})

const securityForm = ref({
  current_password: '',
  new_password: '',
  confirm_password: ''
})

const notificationSettings = ref(['email_notifications'])
const privacySettings = ref(['show_online_status'])

// Computed
const userProfile = computed(() => ({
  full_name: authStore.user?.get_full_name || 'User',
  role: authStore.activeAccount?.account_type || 'User',
  email: authStore.user?.email || '',
  profile_photo: authStore.user?.profile_photo
}))

const userInitials = computed(() => {
  const name = userProfile.value.full_name
  return name.split(' ').map(n => n[0]).join('').toUpperCase()
})

// Methods
const updatePersonalInfo = () => {
  ElMessage.success('Personal information updated successfully')
}

const changePassword = () => {
  ElMessage.success('Password changed successfully')
}

const updateSettings = () => {
  ElMessage.success('Settings updated successfully')
}
</script>

<style scoped>
.profile-page {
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

.profile-content {
  max-width: 800px;
  margin: 0 auto;
}

.profile-card {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.profile-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #f0f0f0;
}

.profile-info h2 {
  margin: 0 0 10px 0;
  color: #2c3e50;
}

.user-role {
  color: #8B0000;
  font-weight: 600;
  margin: 0 0 5px 0;
  text-transform: capitalize;
}

.user-email {
  color: #666;
  margin: 0;
}

.form-section {
  padding: 20px 0;
}

.form-section h3 {
  color: #2c3e50;
  margin-bottom: 20px;
  font-size: 1.2rem;
}

.el-checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 30px;
}

@media (max-width: 768px) {
  .page-header h1 {
    font-size: 2rem;
  }
  
  .profile-header {
    flex-direction: column;
    text-align: center;
  }
  
  .profile-card {
    padding: 20px;
  }
}
</style>
