import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresGuest: true }
  },
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    component: () => import('@/layouts/FacultyLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue')
      }
    ]
  },
  {
    path: '/teaching-assignments',
    component: () => import('@/layouts/FacultyLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'TeachingAssignments',
        component: () => import('@/views/TeachingAssignments.vue')
      }
    ]
  },
  {
    path: '/course-roster',
    component: () => import('@/layouts/FacultyLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: ':sectionId',
        name: 'CourseRoster',
        component: () => import('@/views/CourseRoster.vue')
      }
    ]
  },
  {
    path: '/grade-submission',
    component: () => import('@/layouts/FacultyLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: ':sectionId',
        name: 'GradeSubmission',
        component: () => import('@/views/GradeSubmission.vue')
      }
    ]
  },
  {
    path: '/attendance',
    component: () => import('@/layouts/FacultyLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: ':sectionId',
        name: 'Attendance',
        component: () => import('@/views/Attendance.vue')
      }
    ]
  },
  {
    path: '/course-materials',
    component: () => import('@/layouts/FacultyLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: ':sectionId',
        name: 'CourseMaterials',
        component: () => import('@/views/CourseMaterials.vue')
      }
    ]
  },
  {
    path: '/complaints',
    component: () => import('@/layouts/FacultyLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Complaints',
        component: () => import('@/views/Complaints.vue')
      }
    ]
  },
  {
    path: '/setup-readiness',
    component: () => import('@/layouts/FacultyLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'SetupReadiness',
        component: () => import('@/views/SetupReadiness.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory('/faculty/'),
  routes
})

router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()
  
  authStore.initializeAuth()
  
  if (to.meta.requiresAuth) {
    if (!authStore.isAuthenticated) {
      const result = await authStore.getCurrentUser()
      if (!result.success) {
        next('/login')
        return
      }
    }
  }
  
  if (to.meta.requiresGuest && authStore.isAuthenticated) {
    next('/dashboard')
    return
  }
  
  next()
})

export default router

