<template>
  <div class="student-portal">
    <!-- Welcome Header -->
    <div class="portal-header">
      <div class="student-info">
        <div class="student-avatar">
          <el-avatar :size="80" :src="studentAvatar">
            {{ studentInitials }}
          </el-avatar>
        </div>
        <div class="student-details">
          <h1>Welcome back, {{ studentName }}!</h1>
          <p class="student-id">Student ID: {{ studentId }}</p>
          <p class="student-program">{{ studentProgram }} - {{ academicYear }}</p>
          <div class="student-status">
            <el-tag :type="statusType" size="large">{{ studentStatus }}</el-tag>
          </div>
        </div>
      </div>
      <div class="quick-actions">
        <el-button type="primary" @click="makePayment">
          <el-icon><Money /></el-icon>
          Make Payment
        </el-button>
        <el-button type="success" @click="viewGrades">
          <el-icon><Trophy /></el-icon>
          View Grades
        </el-button>
        <el-button type="info" @click="viewSchedule">
          <el-icon><Calendar /></el-icon>
          My Schedule
        </el-button>
      </div>
    </div>

    <!-- Important Notices -->
    <div class="notices-section" v-if="importantNotices.length > 0">
      <h3>Important Notices</h3>
      <div class="notices-grid">
        <div class="notice-card" v-for="notice in importantNotices" :key="notice.id" :class="notice.type">
          <div class="notice-icon">
            <el-icon>
              <component :is="notice.icon" />
            </el-icon>
          </div>
          <div class="notice-content">
            <h4>{{ notice.title }}</h4>
            <p>{{ notice.message }}</p>
            <div class="notice-date">{{ notice.date }}</div>
          </div>
        </div>
      </div>
    </div>
    
    <div class="portal-content">
      <!-- Academic Overview -->
      <div class="overview-section">
        <h2>Academic Overview</h2>
        <div class="overview-grid">
          <div class="overview-card" v-for="item in academicOverview" :key="item.title">
            <div class="card-icon" :class="item.color">
              <el-icon size="24">
                <component :is="item.icon" />
              </el-icon>
            </div>
            <div class="card-content">
              <div class="card-value">{{ item.value }}</div>
              <div class="card-title">{{ item.title }}</div>
              <div class="card-subtitle">{{ item.subtitle }}</div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Quick Links -->
      <div class="quick-links-section">
        <h2>Quick Links</h2>
        <div class="links-grid">
          <div 
            v-for="link in quickLinks" 
            :key="link.name"
            class="link-card"
            @click="navigateTo(link.route)"
          >
            <div class="link-icon" :class="link.color">
              <el-icon size="24">
                <component :is="link.icon" />
              </el-icon>
            </div>
            <div class="link-content">
              <div class="link-title">{{ link.title }}</div>
              <div class="link-description">{{ link.description }}</div>
            </div>
            <div class="link-arrow">
              <el-icon><ArrowRight /></el-icon>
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
import {
  Money, Trophy, Calendar, Document, Reading, Collection, House, ArrowRight,
  Bell, Warning, InfoFilled, SuccessFilled, WarningFilled
} from '@element-plus/icons-vue'

const router = useRouter()
const authStore = useAuthStore()

// State
const academicOverview = ref([
  {
    title: 'Current GPA',
    value: '3.75',
    subtitle: 'Out of 4.0',
    icon: Trophy,
    color: 'success'
  },
  {
    title: 'Credits Earned',
    value: '96',
    subtitle: 'Out of 120 required',
    icon: Document,
    color: 'primary'
  },
  {
    title: 'Current Semester',
    value: 'Semester 2',
    subtitle: 'Year 3',
    icon: Calendar,
    color: 'info'
  },
  {
    title: 'Courses Enrolled',
    value: '5',
    subtitle: 'This semester',
    icon: Reading,
    color: 'warning'
  }
])

const importantNotices = ref([
  {
    id: 1,
    type: 'warning',
    title: 'Payment Due Soon',
    message: 'Your semester fees are due on January 30, 2024. Please make payment to avoid late fees.',
    date: '2 days ago',
    icon: Warning
  },
  {
    id: 2,
    type: 'info',
    title: 'Exam Schedule Released',
    message: 'The exam schedule for Semester 2 has been released. Check your courses for exam dates.',
    date: '1 week ago',
    icon: InfoFilled
  },
  {
    id: 3,
    type: 'success',
    title: 'Scholarship Approved',
    message: 'Congratulations! Your merit scholarship application has been approved.',
    date: '2 weeks ago',
    icon: SuccessFilled
  }
])

const quickLinks = ref([
  {
    name: 'academic',
    title: 'Academic Records',
    description: 'View transcripts, grades, and academic progress',
    icon: Document,
    color: 'primary',
    route: '/academic'
  },
  {
    name: 'finance',
    title: 'Financial Portal',
    description: 'Manage payments, view invoices, and financial aid',
    icon: Money,
    color: 'success',
    route: '/finance'
  },
  {
    name: 'courses',
    title: 'My Courses',
    description: 'View enrolled courses, schedules, and materials',
    icon: Reading,
    color: 'info',
    route: '/courses'
  },
  {
    name: 'library',
    title: 'Library',
    description: 'Search books, view borrowing history, and reservations',
    icon: Collection,
    color: 'warning',
    route: '/library'
  },
  {
    name: 'hostel',
    title: 'Hostel',
    description: 'View accommodation details and make requests',
    icon: House,
    color: 'primary',
    route: '/hostel'
  },
  {
    name: 'events',
    title: 'Events',
    description: 'View university events and activities',
    icon: Calendar,
    color: 'success',
    route: '/events'
  },
  {
    name: 'complaints',
    title: 'Complaints',
    description: 'File complaints and view status',
    icon: WarningFilled,
    color: 'warning',
    route: '/complaints'
  }
])

// Computed
const studentName = computed(() => authStore.user?.get_full_name || 'Student')
const studentInitials = computed(() => {
  const name = studentName.value
  return name.split(' ').map(n => n[0]).join('').toUpperCase()
})
const studentAvatar = computed(() => authStore.user?.profile_photo)
const studentId = computed(() => authStore.activeAccount?.student_id || 'N/A')
const studentProgram = computed(() => authStore.activeAccount?.program || 'N/A')
const academicYear = computed(() => '2024/2025')
const studentStatus = computed(() => 'Active')
const statusType = computed(() => 'success')

// Methods
const makePayment = () => {
  router.push('/finance')
}

const viewGrades = () => {
  router.push('/grades')
}

const viewSchedule = () => {
  router.push('/schedule')
}

const navigateTo = (route) => {
  router.push(route)
}

onMounted(() => {
  loadStudentData()
})

const loadStudentData = async () => {
  // TODO: Load actual student data from API
  console.log('Loading student portal data')
}
</script>

<style scoped>
.student-portal {
  padding: 20px;
}

.portal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  margin-bottom: 30px;
}

.student-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.student-details h1 {
  color: #2c3e50;
  font-size: 2rem;
  font-weight: 700;
  margin: 0 0 10px 0;
}

.student-id {
  color: #8B0000;
  font-weight: 600;
  margin: 0 0 5px 0;
}

.student-program {
  color: #666;
  margin: 0 0 15px 0;
}

.student-status {
  margin-top: 10px;
}

.quick-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.notices-section {
  margin-bottom: 30px;
}

.notices-section h3 {
  color: #2c3e50;
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0 0 20px 0;
}

.notices-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
}

.notice-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: flex-start;
  gap: 15px;
  border-left: 4px solid;
  transition: transform 0.3s ease;
}

.notice-card:hover {
  transform: translateY(-2px);
}

.notice-card.warning {
  border-left-color: #ffc107;
}

.notice-card.info {
  border-left-color: #17a2b8;
}

.notice-card.success {
  border-left-color: #28a745;
}

.notice-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  flex-shrink: 0;
}

.notice-card.warning .notice-icon {
  background-color: #ffc107;
}

.notice-card.info .notice-icon {
  background-color: #17a2b8;
}

.notice-card.success .notice-icon {
  background-color: #28a745;
}

.notice-content h4 {
  margin: 0 0 10px 0;
  color: #2c3e50;
  font-size: 1.1rem;
  font-weight: 600;
}

.notice-content p {
  margin: 0 0 10px 0;
  color: #666;
  font-size: 0.9rem;
  line-height: 1.5;
}

.notice-date {
  color: #999;
  font-size: 0.8rem;
  font-weight: 500;
}

.portal-content {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.overview-section h2,
.quick-links-section h2 {
  color: #2c3e50;
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0 0 20px 0;
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.overview-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 15px;
  transition: transform 0.3s ease;
}

.overview-card:hover {
  transform: translateY(-5px);
}

.card-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.card-icon.primary {
  background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
}

.card-icon.success {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
}

.card-icon.info {
  background: linear-gradient(135deg, #17a2b8 0%, #6f42c1 100%);
}

.card-icon.warning {
  background: linear-gradient(135deg, #ffc107 0%, #fd7e14 100%);
}

.card-value {
  font-size: 1.8rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 5px;
}

.card-title {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 5px;
}

.card-subtitle {
  color: #999;
  font-size: 0.8rem;
}

.links-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
}

.link-card {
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

.link-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 15px rgba(0, 0, 0, 0.15);
}

.link-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.link-icon.primary {
  background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
}

.link-icon.success {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
}

.link-icon.info {
  background: linear-gradient(135deg, #17a2b8 0%, #6f42c1 100%);
}

.link-icon.warning {
  background: linear-gradient(135deg, #ffc107 0%, #fd7e14 100%);
}

.link-content {
  flex: 1;
}

.link-title {
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 5px;
}

.link-description {
  color: #666;
  font-size: 0.9rem;
}

.link-arrow {
  color: #999;
}

@media (max-width: 768px) {
  .portal-header {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }
  
  .student-info {
    flex-direction: column;
    text-align: center;
  }
  
  .quick-actions {
    justify-content: center;
  }
  
  .overview-grid {
    grid-template-columns: 1fr;
  }
  
  .links-grid {
    grid-template-columns: 1fr;
  }
}
</style>
