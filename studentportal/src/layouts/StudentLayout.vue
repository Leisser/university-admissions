<template>
  <div class="student-layout">
    <!-- Sidebar -->
    <div class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-header">
        <div class="logo">
          <el-icon size="24" color="white">
            <User />
          </el-icon>
          <span v-if="!sidebarCollapsed" class="logo-text">Student Portal</span>
        </div>
        <el-button 
          type="text" 
          @click="toggleSidebar"
          class="collapse-btn"
        >
          <el-icon>
            <Fold v-if="!sidebarCollapsed" />
            <Expand v-else />
          </el-icon>
        </el-button>
      </div>
      
      <div class="sidebar-content">
        <el-menu
          :default-active="activeMenu"
          :collapse="sidebarCollapsed"
          :unique-opened="true"
          background-color="transparent"
          text-color="rgba(255, 255, 255, 0.8)"
          active-text-color="white"
          @select="handleMenuSelect"
        >
          <el-menu-item index="StudentPortal">
            <el-icon><House /></el-icon>
            <template #title>Dashboard</template>
          </el-menu-item>
          
          <el-menu-item index="StudentAcademic">
            <el-icon><Document /></el-icon>
            <template #title>Academic Records</template>
          </el-menu-item>
          
          <el-menu-item index="StudentFinance">
            <el-icon><Money /></el-icon>
            <template #title>Financial Portal</template>
          </el-menu-item>
          
          <el-menu-item index="StudentCourses">
            <el-icon><Reading /></el-icon>
            <template #title>My Courses</template>
          </el-menu-item>
          
          <el-menu-item index="StudentGrades">
            <el-icon><Trophy /></el-icon>
            <template #title>Grades & GPA</template>
          </el-menu-item>
          
          <el-menu-item index="StudentLibrary">
            <el-icon><Collection /></el-icon>
            <template #title>Library</template>
          </el-menu-item>
          
          <el-menu-item index="StudentHostel">
            <el-icon><House /></el-icon>
            <template #title>Hostel</template>
          </el-menu-item>
          
          <el-menu-item index="StudentEvents">
            <el-icon><Calendar /></el-icon>
            <template #title>Events</template>
          </el-menu-item>
        </el-menu>
      </div>
    </div>

    <!-- Main Content -->
    <div class="main-content" :class="{ 'sidebar-collapsed': sidebarCollapsed }">
      <!-- Header -->
      <div class="header">
        <div class="header-left">
          <h2 class="page-title">{{ pageTitle }}</h2>
        </div>
        
        <div class="header-right">
          <!-- Notifications -->
          <el-badge :value="notificationCount" :hidden="notificationCount === 0">
            <el-button type="text" @click="showNotifications">
              <el-icon size="20">
                <Bell />
              </el-icon>
            </el-button>
          </el-badge>
          
          <!-- User Menu -->
          <el-dropdown @command="handleUserCommand">
            <div class="user-info">
              <el-avatar :size="32" :src="userAvatar">
                {{ userInitials }}
              </el-avatar>
              <div class="user-details" v-if="!sidebarCollapsed">
                <div class="user-name">{{ userFullName }}</div>
                <div class="user-id">{{ studentId }}</div>
              </div>
              <el-icon class="dropdown-icon">
                <ArrowDown />
              </el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  Profile
                </el-dropdown-item>
                <el-dropdown-item command="settings">
                  <el-icon><Setting /></el-icon>
                  Settings
                </el-dropdown-item>
                <el-dropdown-item command="help" divided>
                  <el-icon><QuestionFilled /></el-icon>
                  Help & Support
                </el-dropdown-item>
                <el-dropdown-item command="logout" divided>
                  <el-icon><SwitchButton /></el-icon>
                  Logout
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>

      <!-- Page Content -->
      <div class="page-content">
        <router-view />
      </div>
    </div>

    <!-- Help Dialog -->
    <el-dialog
      v-model="showHelpDialog"
      title="Help & Support"
      width="600px"
    >
      <div class="help-content">
        <h3>Need Help?</h3>
        <p>We're here to assist you with any questions or issues you may have.</p>
        
        <div class="help-options">
          <div class="help-option">
            <el-icon size="24" color="#8B0000"><Phone /></el-icon>
            <div>
              <h4>Contact Support</h4>
              <p>Call: +256 700 123 456</p>
              <p>Email: support@university.edu</p>
            </div>
          </div>
          
          <div class="help-option">
            <el-icon size="24" color="#8B0000"><Document /></el-icon>
            <div>
              <h4>Documentation</h4>
              <p>View user guides and tutorials</p>
            </div>
          </div>
          
          <div class="help-option">
            <el-icon size="24" color="#8B0000"><ChatDotRound /></el-icon>
            <div>
              <h4>Live Chat</h4>
              <p>Chat with our support team</p>
            </div>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'
import {
  User, Fold, Expand, House, Document, Money, Reading, Trophy,
  Collection, Calendar, Bell, ArrowDown, Setting, QuestionFilled,
  SwitchButton, Phone, ChatDotRound
} from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// State
const sidebarCollapsed = ref(false)
const showHelpDialog = ref(false)
const notificationCount = ref(3)

// Computed
const activeMenu = computed(() => route.name)
const pageTitle = computed(() => route.meta.title || 'Student Portal')
const userFullName = computed(() => authStore.user?.get_full_name || 'Student')
const userInitials = computed(() => {
  const name = userFullName.value
  return name.split(' ').map(n => n[0]).join('').toUpperCase()
})
const userAvatar = computed(() => authStore.user?.profile_photo)
const studentId = computed(() => authStore.activeAccount?.student_id || 'N/A')

// Methods
const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

const handleMenuSelect = (index) => {
  const routes = {
    'StudentPortal': '/portal',
    'StudentAcademic': '/academic',
    'StudentFinance': '/finance',
    'StudentCourses': '/courses',
    'StudentGrades': '/grades',
    'StudentLibrary': '/library',
    'StudentHostel': '/hostel',
    'StudentEvents': '/events'
  }
  
  if (routes[index]) {
    router.push(routes[index])
  }
}

const handleUserCommand = (command) => {
  switch (command) {
    case 'profile':
      ElMessage.info('Profile management coming soon')
      break
    case 'settings':
      ElMessage.info('Settings coming soon')
      break
    case 'help':
      showHelpDialog.value = true
      break
    case 'logout':
      authStore.logout()
      router.push('/login')
      break
  }
}

const showNotifications = () => {
  ElMessage.info('Notifications feature coming soon')
}
</script>

<style scoped>
.student-layout {
  display: flex;
  min-height: 100vh;
  background-color: #f5f5f5;
}

.sidebar {
  width: 250px;
  background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
  transition: width 0.3s ease;
  display: flex;
  flex-direction: column;
}

.sidebar.collapsed {
  width: 64px;
}

.sidebar-header {
  padding: 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  color: white;
}

.logo-text {
  font-size: 1.2rem;
  font-weight: 700;
}

.collapse-btn {
  color: white !important;
}

.sidebar-content {
  flex: 1;
  overflow-y: auto;
}

.sidebar-content .el-menu {
  border: none;
}

.sidebar-content .el-menu-item,
.sidebar-content .el-sub-menu__title {
  height: 50px;
  line-height: 50px;
  margin: 2px 10px;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.sidebar-content .el-menu-item:hover,
.sidebar-content .el-sub-menu__title:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.sidebar-content .el-menu-item.is-active {
  background-color: rgba(255, 255, 255, 0.2);
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  transition: margin-left 0.3s ease;
}

.main-content.sidebar-collapsed {
  margin-left: 0;
}

.header {
  background: white;
  padding: 0 30px;
  height: 70px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  z-index: 100;
}

.page-title {
  margin: 0;
  color: #2c3e50;
  font-size: 1.5rem;
  font-weight: 600;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 8px;
  transition: background-color 0.3s ease;
}

.user-info:hover {
  background-color: #f5f5f5;
}

.user-details {
  text-align: left;
}

.user-name {
  font-weight: 600;
  color: #2c3e50;
  font-size: 0.9rem;
}

.user-id {
  color: #8B0000;
  font-size: 0.8rem;
  font-weight: 600;
}

.dropdown-icon {
  color: #999;
}

.page-content {
  flex: 1;
  padding: 30px;
  overflow-y: auto;
}

.help-content h3 {
  color: #2c3e50;
  margin-bottom: 15px;
}

.help-content p {
  color: #666;
  margin-bottom: 20px;
}

.help-options {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.help-option {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.help-option:hover {
  border-color: #8B0000;
  background-color: #fff8f8;
}

.help-option h4 {
  margin: 0 0 5px 0;
  color: #2c3e50;
  font-size: 1rem;
}

.help-option p {
  margin: 0;
  color: #666;
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    left: -250px;
    z-index: 1000;
    height: 100vh;
  }
  
  .sidebar:not(.collapsed) {
    left: 0;
  }
  
  .main-content {
    margin-left: 0;
  }
  
  .header {
    padding: 0 20px;
  }
  
  .page-content {
    padding: 20px;
  }
}
</style>
