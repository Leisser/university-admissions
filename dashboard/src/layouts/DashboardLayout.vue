<template>
  <div class="dashboard-layout">
    <!-- Sidebar -->
    <div class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-header">
        <div class="logo">
          <el-icon size="24" color="white">
            <School />
          </el-icon>
          <span v-if="!sidebarCollapsed" class="logo-text">UMS Dashboard</span>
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
          <template v-for="item in menuItems" :key="item.name">
            <el-menu-item 
              v-if="!item.children" 
              :index="item.name"
              :disabled="!item.accessible"
            >
              <el-icon>
                <component :is="item.icon" />
              </el-icon>
              <template #title>{{ item.label }}</template>
            </el-menu-item>
            
            <el-sub-menu v-else :index="item.name">
              <template #title>
                <el-icon>
                  <component :is="item.icon" />
                </el-icon>
                <span>{{ item.label }}</span>
              </template>
              <el-menu-item 
                v-for="child in item.children" 
                :key="child.name"
                :index="child.name"
                :disabled="!child.accessible"
              >
                <el-icon>
                  <component :is="child.icon" />
                </el-icon>
                <template #title>{{ child.label }}</template>
              </el-menu-item>
            </el-sub-menu>
          </template>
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

    <!-- Account Switch Dialog -->
    <el-dialog
      v-model="showAccountSwitch"
      title="Switch Account"
      width="500px"
    >
      <div class="account-list">
        <div 
          v-for="account in userAccounts" 
          :key="account.id"
          class="account-item"
          :class="{ active: account.id === activeAccountId }"
          @click="switchAccount(account.id)"
        >
          <div class="account-info">
            <div class="account-type">{{ account.account_type }}</div>
            <div class="account-university">{{ account.university.name }}</div>
          </div>
          <el-icon v-if="account.id === activeAccountId" color="#8B0000">
            <Check />
          </el-icon>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { usePermissionStore } from '@/stores/permissions'
import { ElMessage } from 'element-plus'
import {
  School, Fold, Expand, Bell, ArrowDown, User, Setting,
  Switch, SwitchButton, Check, Monitor, UserFilled, Document,
  Money, Reading, DataAnalysis, Trophy, Collection, House,
  Calendar, Setting as SettingIcon
} from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const permissionStore = usePermissionStore()

// State
const sidebarCollapsed = ref(false)
const showAccountSwitch = ref(false)
const notificationCount = ref(0)

// Computed
const activeMenu = computed(() => route.name)
const pageTitle = computed(() => route.meta.title || 'Dashboard')
const userFullName = computed(() => authStore.user?.get_full_name || 'User')
const userInitials = computed(() => {
  const name = userFullName.value
  return name.split(' ').map(n => n[0]).join('').toUpperCase()
})
const userAvatar = computed(() => authStore.user?.profile_photo)
const userRole = computed(() => authStore.activeAccount?.account_type || 'User')
const activeAccountId = computed(() => authStore.activeAccount?.id)
const userAccounts = computed(() => authStore.user?.accounts || [])

const menuItems = computed(() => {
  const accountType = authStore.activeAccount?.account_type
  
  const baseMenuItems = [
    {
      name: 'Dashboard',
      label: 'Dashboard',
      icon: Monitor,
      route: '/dashboard',
      accessible: true
    }
  ]

  if (accountType === 'staff' || accountType === 'admin') {
    baseMenuItems.push(
      {
        name: 'management',
        label: 'Management',
        icon: User,
        children: [
          {
            name: 'UserManagement',
            label: 'Users',
            icon: User,
            route: '/admin/users',
            accessible: permissionStore.checkPermission('users.view')
          },
          {
            name: 'StudentManagement',
            label: 'Students',
            icon: UserFilled,
            route: '/admin/students',
            accessible: permissionStore.checkPermission('students.view')
          },
          {
            name: 'AdmissionManagement',
            label: 'Admissions',
            icon: Document,
            route: '/admin/admissions',
            accessible: permissionStore.checkPermission('admissions.view')
          }
        ]
      },
      {
        name: 'finance',
        label: 'Finance',
        icon: Money,
        children: [
          {
            name: 'FinanceDashboard',
            label: 'Dashboard',
            icon: Monitor,
            route: '/finance',
            accessible: permissionStore.checkPermission('finance.view')
          },
          {
            name: 'FeeStructures',
            label: 'Fee Structures',
            icon: Document,
            route: '/finance/fee-structures',
            accessible: permissionStore.checkPermission('fee_structures.view')
          },
          {
            name: 'Invoices',
            label: 'Invoices',
            icon: Document,
            route: '/finance/invoices',
            accessible: permissionStore.checkPermission('invoices.view')
          },
          {
            name: 'Payments',
            label: 'Payments',
            icon: Money,
            route: '/finance/payments',
            accessible: permissionStore.checkPermission('payments.view')
          },
          {
            name: 'FinancialAid',
            label: 'Financial Aid',
            icon: Trophy,
            route: '/finance/financial-aid',
            accessible: permissionStore.checkPermission('financial_aid.view')
          }
        ]
      },
      {
        name: 'academic',
        label: 'Academic',
        icon: Reading,
        children: [
          {
            name: 'AcademicManagement',
            label: 'Management',
            icon: Reading,
            route: '/admin/academic',
            accessible: permissionStore.checkPermission('academic.view')
          },
          {
            name: 'Courses',
            label: 'Courses',
            icon: Collection,
            route: '/admin/courses',
            accessible: permissionStore.checkPermission('courses.view')
          },
          {
            name: 'Grades',
            label: 'Grades',
            icon: Trophy,
            route: '/admin/grades',
            accessible: permissionStore.checkPermission('grades.view')
          }
        ]
      },
      {
        name: 'Reports',
        label: 'Reports',
        icon: DataAnalysis,
        route: '/admin/reports',
        accessible: permissionStore.checkPermission('reports.view')
      },
      {
        name: 'SystemSettings',
        label: 'Settings',
        icon: SettingIcon,
        route: '/admin/settings',
        accessible: permissionStore.checkPermission('settings.view')
      }
    )
  }

  return baseMenuItems
})

// Methods
const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

const handleMenuSelect = (index) => {
  const findRoute = (items, name) => {
    for (const item of items) {
      if (item.name === name && item.route) {
        return item.route
      }
      if (item.children) {
        const childRoute = findRoute(item.children, name)
        if (childRoute) return childRoute
      }
    }
    return null
  }
  
  const route = findRoute(menuItems.value, index)
  if (route) {
    router.push(route)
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
      showAccountSwitch.value = true
      break
    case 'logout':
      authStore.logout()
      router.push('/login')
      break
  }
}

const switchAccount = async (accountId) => {
  const result = await authStore.switchAccount(accountId)
  if (result.success) {
    ElMessage.success('Account switched successfully')
    showAccountSwitch.value = false
    await permissionStore.loadUserPermissions()
  } else {
    ElMessage.error(result.error)
  }
}

const showNotifications = () => {
  ElMessage.info('Notifications feature coming soon')
}

onMounted(() => {
  if (userAccounts.value.length === 0) {
    authStore.fetchCurrentUser()
  }
})
</script>

<style scoped>
.dashboard-layout {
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

.account-list {
  max-height: 400px;
  overflow-y: auto;
}

.account-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 15px;
  border: 2px solid #f0f0f0;
  border-radius: 8px;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.account-item:hover {
  border-color: #8B0000;
  background-color: #fff8f8;
}

.account-item.active {
  border-color: #8B0000;
  background-color: #fff8f8;
}

.account-type {
  font-weight: 600;
  color: #2c3e50;
  text-transform: capitalize;
}

.account-university {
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
