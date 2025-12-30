<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <h1>Welcome to University Management System</h1>
      <p>Manage your university operations efficiently</p>
    </div>
    
    <div class="dashboard-content">
      <div class="stats-grid">
        <div class="stat-card" v-for="stat in stats" :key="stat.title">
          <div class="stat-icon" :class="stat.color">
            <el-icon size="24">
              <component :is="stat.icon" />
            </el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stat.value }}</div>
            <div class="stat-title">{{ stat.title }}</div>
          </div>
        </div>
      </div>
      
      <div class="dashboard-grid">
        <div class="dashboard-card">
          <div class="card-header">
            <h3>Quick Actions</h3>
          </div>
          <div class="card-content">
            <div class="action-buttons">
              <el-button 
                v-for="action in quickActions" 
                :key="action.name"
                :type="action.type"
                :icon="action.icon"
                @click="handleQuickAction(action.route)"
              >
                {{ action.label }}
              </el-button>
            </div>
          </div>
        </div>
        
        <div class="dashboard-card">
          <div class="card-header">
            <h3>Recent Activity</h3>
          </div>
          <div class="card-content">
            <div class="activity-list">
              <div 
                v-for="activity in recentActivities" 
                :key="activity.id"
                class="activity-item"
              >
                <div class="activity-icon">
                  <el-icon>
                    <component :is="activity.icon" />
                  </el-icon>
                </div>
                <div class="activity-content">
                  <div class="activity-title">{{ activity.title }}</div>
                  <div class="activity-time">{{ activity.time }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { usePermissionStore } from '@/stores/permissions'
import {
  User, UserFilled, Document, Money, Calendar, Trophy,
  Plus, Edit, Delete, View
} from '@element-plus/icons-vue'

const router = useRouter()
const authStore = useAuthStore()
const permissionStore = usePermissionStore()

// State
const stats = ref([
  { title: 'Total Users', value: '1,234', icon: User, color: 'primary' },
  { title: 'Active Students', value: '856', icon: UserFilled, color: 'success' },
  { title: 'Pending Applications', value: '42', icon: Document, color: 'warning' },
  { title: 'Total Revenue', value: 'UGX 2.5M', icon: Money, color: 'info' }
])

const recentActivities = ref([
  { id: 1, title: 'New student registered', time: '2 hours ago', icon: User },
  { id: 2, title: 'Payment received', time: '4 hours ago', icon: Money },
  { id: 3, title: 'Application approved', time: '6 hours ago', icon: Document },
  { id: 4, title: 'Grade updated', time: '8 hours ago', icon: Trophy }
])

// Computed
const quickActions = computed(() => {
  const accountType = authStore.activeAccount?.account_type
  
  const actions = {
    student: [
      { name: 'view-grades', label: 'View Grades', icon: Trophy, type: 'primary', route: '/student/grades' },
      { name: 'make-payment', label: 'Make Payment', icon: Money, type: 'success', route: '/student/finance' },
      { name: 'view-courses', label: 'My Courses', icon: Document, type: 'info', route: '/student/courses' }
    ],
    staff: [
      { name: 'manage-students', label: 'Manage Students', icon: UserFilled, type: 'primary', route: '/admin/students' },
      { name: 'view-applications', label: 'View Applications', icon: Document, type: 'success', route: '/admin/admissions' },
      { name: 'financial-dashboard', label: 'Financial Dashboard', icon: Money, type: 'info', route: '/finance' }
    ],
    applicant: [
      { name: 'view-applications', label: 'My Applications', icon: Document, type: 'primary', route: '/applicant/applications' },
      { name: 'browse-programs', label: 'Browse Programs', icon: Calendar, type: 'success', route: '/applicant/programs' }
    ]
  }
  
  return actions[accountType] || []
})

// Methods
const handleQuickAction = (route) => {
  router.push(route)
}

onMounted(() => {
  // Load dashboard data based on user role
  loadDashboardData()
})

const loadDashboardData = async () => {
  // TODO: Load actual dashboard data from API
  console.log('Loading dashboard data for:', authStore.activeAccount?.account_type)
}
</script>

<style scoped>
.dashboard {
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

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 15px;
  transition: transform 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.stat-icon.primary {
  background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
}

.stat-icon.success {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
}

.stat-icon.warning {
  background: linear-gradient(135deg, #ffc107 0%, #fd7e14 100%);
}

.stat-icon.info {
  background: linear-gradient(135deg, #17a2b8 0%, #6f42c1 100%);
}

.stat-value {
  font-size: 1.8rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 5px;
}

.stat-title {
  color: #666;
  font-size: 0.9rem;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 20px;
}

.dashboard-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.card-header {
  background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
  color: white;
  padding: 20px;
}

.card-header h3 {
  margin: 0;
  font-size: 1.2rem;
  font-weight: 600;
}

.card-content {
  padding: 20px;
}

.action-buttons {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.action-buttons .el-button {
  justify-content: flex-start;
  height: 45px;
}

.activity-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.activity-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 10px;
  border-radius: 8px;
  transition: background-color 0.3s ease;
}

.activity-item:hover {
  background-color: #f8f9fa;
}

.activity-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background-color: #8B0000;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
}

.activity-title {
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 5px;
}

.activity-time {
  color: #666;
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .dashboard-header h1 {
    font-size: 2rem;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
}
</style>
