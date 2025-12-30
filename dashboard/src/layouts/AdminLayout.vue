<template>
  <div class="admin-layout">
    <!-- Sidebar -->
    <div class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-header">
        <div class="logo">
          <el-icon size="24" color="white">
            <Setting />
          </el-icon>
          <span v-if="!sidebarCollapsed" class="logo-text">Admin Panel</span>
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
          <el-menu-item index="AdminDashboard">
            <el-icon><Monitor /></el-icon>
            <template #title>Dashboard</template>
          </el-menu-item>
          
          <el-sub-menu index="management">
            <template #title>
              <el-icon><User /></el-icon>
              <span>Management</span>
            </template>
            <el-menu-item index="UserManagement">
              <el-icon><UserFilled /></el-icon>
              <template #title>Users</template>
            </el-menu-item>
            <el-menu-item index="StudentManagement">
              <el-icon><Avatar /></el-icon>
              <template #title>Students</template>
            </el-menu-item>
            <el-menu-item index="AdmissionManagement">
              <el-icon><Document /></el-icon>
              <template #title>Admissions</template>
            </el-menu-item>
          </el-sub-menu>
          
          <el-sub-menu index="finance">
            <template #title>
              <el-icon><Money /></el-icon>
              <span>Finance</span>
            </template>
            <el-menu-item index="FinanceDashboard">
              <el-icon><TrendCharts /></el-icon>
              <template #title>Dashboard</template>
            </el-menu-item>
            <el-menu-item index="FeeStructures">
              <el-icon><List /></el-icon>
              <template #title>Fee Structures</template>
            </el-menu-item>
            <el-menu-item index="Invoices">
              <el-icon><Document /></el-icon>
              <template #title>Invoices</template>
            </el-menu-item>
            <el-menu-item index="Payments">
              <el-icon><CreditCard /></el-icon>
              <template #title>Payments</template>
            </el-menu-item>
            <el-menu-item index="FinancialAid">
              <el-icon><Trophy /></el-icon>
              <template #title>Financial Aid</template>
            </el-menu-item>
            <el-menu-item index="Refunds">
              <el-icon><RefreshLeft /></el-icon>
              <template #title>Refunds</template>
            </el-menu-item>
          </el-sub-menu>
          
          <el-sub-menu index="academic">
            <template #title>
              <el-icon><Reading /></el-icon>
              <span>Academic</span>
            </template>
            <el-menu-item index="AcademicManagement">
              <el-icon><Notebook /></el-icon>
              <template #title>Management</template>
            </el-menu-item>
            <el-menu-item index="Courses">
              <el-icon><Collection /></el-icon>
              <template #title>Courses</template>
            </el-menu-item>
            <el-menu-item index="Grades">
              <el-icon><Trophy /></el-icon>
              <template #title>Grades</template>
            </el-menu-item>
          </el-sub-menu>
          
          <el-menu-item index="Reports">
            <el-icon><DataAnalysis /></el-icon>
            <template #title>Reports</template>
          </el-menu-item>
          
          <el-menu-item index="SystemSettings">
            <el-icon><Setting /></el-icon>
            <template #title>Settings</template>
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
          <!-- Quick Actions -->
          <div class="quick-actions">
            <el-button type="primary" size="small" @click="showQuickActions">
              <el-icon><Plus /></el-icon>
              Quick Actions
            </el-button>
          </div>
          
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
                <div class="user-role">{{ userRole }}</div>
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
                <el-dropdown-item command="switch-account" divided>
                  <el-icon><Switch /></el-icon>
                  Switch Account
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

    <!-- Quick Actions Dialog -->
    <el-dialog
      v-model="showQuickActionsDialog"
      title="Quick Actions"
      width="600px"
    >
      <div class="quick-actions-grid">
        <div class="action-item" @click="createUser">
          <el-icon size="24"><User /></el-icon>
          <span>Create User</span>
        </div>
        <div class="action-item" @click="createStudent">
          <el-icon size="24"><Avatar /></el-icon>
          <span>Add Student</span>
        </div>
        <div class="action-item" @click="createInvoice">
          <el-icon size="24"><Document /></el-icon>
          <span>Create Invoice</span>
        </div>
        <div class="action-item" @click="generateReport">
          <el-icon size="24"><DataAnalysis /></el-icon>
          <span>Generate Report</span>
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
  Setting, Fold, Expand, Monitor, User, UserFilled, Avatar,
  Document, Money, TrendCharts, List, CreditCard, Trophy,
  RefreshLeft, Reading, Notebook, Collection, DataAnalysis,
  Plus, Bell, ArrowDown, Switch, SwitchButton
} from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// State
const sidebarCollapsed = ref(false)
const showQuickActionsDialog = ref(false)
const notificationCount = ref(3)

// Computed
const activeMenu = computed(() => route.name)
const pageTitle = computed(() => route.meta.title || 'Admin Dashboard')
const userFullName = computed(() => authStore.user?.get_full_name || 'Admin')
const userInitials = computed(() => {
  const name = userFullName.value
  return name.split(' ').map(n => n[0]).join('').toUpperCase()
})
const userAvatar = computed(() => authStore.user?.profile_photo)
const userRole = computed(() => authStore.activeAccount?.account_type || 'Staff')

// Methods
const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

const handleMenuSelect = (index) => {
  const routes = {
    'AdminDashboard': '/admin',
    'UserManagement': '/admin/users',
    'StudentManagement': '/admin/students',
    'AdmissionManagement': '/admin/admissions',
    'FinanceDashboard': '/finance',
    'FeeStructures': '/finance/fee-structures',
    'Invoices': '/finance/invoices',
    'Payments': '/finance/payments',
    'FinancialAid': '/finance/financial-aid',
    'Refunds': '/finance/refunds',
    'AcademicManagement': '/admin/academic',
    'Courses': '/admin/courses',
    'Grades': '/admin/grades',
    'Reports': '/admin/reports',
    'SystemSettings': '/admin/settings'
  }
  
  if (routes[index]) {
    router.push(routes[index])
  }
}

const handleUserCommand = (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'settings':
      router.push('/settings')
      break
    case 'switch-account':
      ElMessage.info('Account switching coming soon')
      break
    case 'logout':
      authStore.logout()
      router.push('/login')
      break
  }
}

const showQuickActions = () => {
  showQuickActionsDialog.value = true
}

const showNotifications = () => {
  ElMessage.info('Notifications feature coming soon')
}

const createUser = () => {
  showQuickActionsDialog.value = false
  router.push('/admin/users')
}

const createStudent = () => {
  showQuickActionsDialog.value = false
  router.push('/admin/students')
}

const createInvoice = () => {
  showQuickActionsDialog.value = false
  router.push('/finance/invoices')
}

const generateReport = () => {
  showQuickActionsDialog.value = false
  router.push('/admin/reports')
}
</script>

<style scoped>
.admin-layout {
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

.quick-actions {
  display: flex;
  gap: 10px;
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

.user-role {
  color: #8B0000;
  font-size: 0.8rem;
  text-transform: capitalize;
}

.dropdown-icon {
  color: #999;
}

.page-content {
  flex: 1;
  padding: 30px;
  overflow-y: auto;
}

.quick-actions-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 20px;
  border: 2px solid #f0f0f0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-item:hover {
  border-color: #8B0000;
  background-color: #fff8f8;
  transform: translateY(-2px);
}

.action-item span {
  font-weight: 600;
  color: #2c3e50;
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
  
  .quick-actions-grid {
    grid-template-columns: 1fr;
  }
}
</style>
