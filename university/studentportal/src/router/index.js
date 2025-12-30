import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

// Lazy load components
const Login = () => import('@/views/Login.vue')
const Register = () => import('@/views/Register.vue')
const Dashboard = () => import('@/views/Dashboard.vue')
const Applications = () => import('@/views/Applications.vue')
const CreateApplication = () => import('@/views/CreateApplication.vue')
const ApplicationDetails = () => import('@/views/ApplicationDetails.vue')
const Documents = () => import('@/views/Documents.vue')
const Profile = () => import('@/views/Profile.vue')
const Payments = () => import('@/views/Payments.vue')
const Enrollment = () => import('@/views/Enrollment.vue')
const StudentDashboard = () => import('@/views/StudentDashboard.vue')
const AcademicRecords = () => import('@/views/AcademicRecords.vue')
const CourseCatalog = () => import('@/views/CourseCatalog.vue')
const Notifications = () => import('@/views/Notifications.vue')
const HelpCenter = () => import('@/views/HelpCenter.vue')
const AcademicCalendar = () => import('@/views/AcademicCalendar.vue')
const Grades = () => import('@/views/Grades.vue')
const Settings = () => import('@/views/Settings.vue')
const Schedule = () => import('@/views/Schedule.vue')
const CourseEnrollment = () => import('@/views/CourseEnrollment.vue')
const DegreeProgress = () => import('@/views/DegreeProgress.vue')
const AcademicStanding = () => import('@/views/AcademicStanding.vue')
const RegistrationHolds = () => import('@/views/RegistrationHolds.vue')
const Waitlists = () => import('@/views/Waitlists.vue')
const RegistrationAppointment = () => import('@/views/RegistrationAppointment.vue')

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresGuest: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: { requiresGuest: true }
  },
  {
    path: '/forgot-password',
    name: 'ForgotPassword',
    component: () => import('@/views/ForgotPassword.vue'),
    meta: { requiresGuest: true }
  },
  {
    path: '/',
    component: () => import('@/layouts/StudentLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: Dashboard
      },
      {
        path: 'applications',
        name: 'Applications',
        component: Applications
      },
      {
        path: 'applications/create',
        name: 'CreateApplication',
        component: CreateApplication
      },
      {
        path: 'applications/:id',
        name: 'ApplicationDetails',
        component: ApplicationDetails,
        props: true
      },
      {
        path: 'documents',
        name: 'Documents',
        component: Documents
      },
      {
        path: 'profile',
        name: 'Profile',
        component: Profile
      },
      {
        path: 'payments',
        name: 'Payments',
        component: Payments
      },
      {
        path: 'enrollment',
        name: 'Enrollment',
        component: Enrollment
      },
      {
        path: 'student',
        name: 'StudentDashboard',
        component: StudentDashboard,
        meta: { requiresStudent: true }
      },
      {
        path: 'academic-records',
        name: 'AcademicRecords',
        component: AcademicRecords
      },
      {
        path: 'courses',
        name: 'CourseCatalog',
        component: CourseCatalog
      },
      {
        path: 'notifications',
        name: 'Notifications',
        component: Notifications
      },
      {
        path: 'help',
        name: 'HelpCenter',
        component: HelpCenter
      },
      {
        path: 'academic-calendar',
        name: 'AcademicCalendar',
        component: AcademicCalendar
      },
      {
        path: 'grades',
        name: 'Grades',
        component: Grades
      },
      {
        path: 'settings',
        name: 'Settings',
        component: Settings
      },
      {
        path: 'schedule',
        name: 'Schedule',
        component: Schedule
      },
      {
        path: 'course-enrollment',
        name: 'CourseEnrollment',
        component: CourseEnrollment
      },
      {
        path: 'degree-progress',
        name: 'DegreeProgress',
        component: DegreeProgress
      },
      {
        path: 'academic-standing',
        name: 'AcademicStanding',
        component: AcademicStanding
      },
      {
        path: 'registration-holds',
        name: 'RegistrationHolds',
        component: RegistrationHolds
      },
      {
        path: 'waitlists',
        name: 'Waitlists',
        component: Waitlists
      },
      {
        path: 'registration-appointment',
        name: 'RegistrationAppointment',
        component: RegistrationAppointment
      },
      {
        path: 'setup-readiness',
        name: 'SetupReadiness',
        component: () => import('@/views/SetupReadiness.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  }
})

// Navigation guards
router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()
  
  // Check if session is expired
  if (authStore.isSessionExpired) {
    authStore.logout()
    next('/login')
    return
  }
  
  // Check if route requires authentication
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/login')
    return
  }
  
  // Check if route requires guest (not authenticated)
  if (to.meta.requiresGuest && authStore.isAuthenticated) {
    next('/dashboard')
    return
  }
  
  // Check if route requires student status
  if (to.meta.requiresStudent && !authStore.isStudent) {
    next('/dashboard')
    return
  }
  
  // Update last activity for authenticated routes
  if (to.meta.requiresAuth && authStore.isAuthenticated) {
    authStore.extendSession()
  }
  
  next()
})

export default router
