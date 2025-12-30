import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresGuest: true }
  },
  {
    path: '/account-selection',
    name: 'AccountSelection',
    component: () => import('@/views/AccountSelection.vue'),
    meta: { requiresAuth: true, requiresAccountSelection: true }
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/admin',
    component: () => import('@/components/layout/AdminLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        redirect: 'users'
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('@/views/Users.vue')
      },
      {
        path: 'accounts-and-roles',
        name: 'AccountsAndRoles',
        component: () => import('@/views/AccountsAndRoles.vue')
      },
      {
        path: 'permissions',
        name: 'Permissions',
        component: () => import('@/views/Permissions.vue')
      },
      {
        path: 'schools',
        name: 'Schools',
        component: () => import('@/views/Schools.vue')
      },
      {
        path: 'departments',
        name: 'Departments',
        component: () => import('@/views/Departments.vue')
      },
      {
        path: 'courses',
        name: 'Courses',
        component: () => import('@/views/Courses.vue')
      },
      {
        path: 'faculty-staff',
        name: 'FacultyStaff',
        component: () => import('@/views/Faculty.vue')
      },
      {
        path: 'faculty',
        name: 'Faculty',
        component: () => import('@/views/FacultyOrganizational.vue')
      },
      {
        path: 'staff',
        name: 'Staff',
        component: () => import('@/views/Staff.vue')
      },
      {
        path: 'academic-management',
        name: 'AcademicManagementHub',
        component: () => import('@/views/AcademicManagementHub.vue')
      },
      {
        path: 'buildings',
        name: 'Buildings',
        component: () => import('@/views/Buildings.vue')
      },
      {
        path: 'academic-terms',
        name: 'AcademicTerms',
        component: () => import('@/views/AcademicTerms.vue')
      },
      {
        path: 'course-sections',
        name: 'CourseSections',
        component: () => import('@/views/CourseSections.vue')
      },
      {
        path: 'auto-processing',
        name: 'AutoProcessing',
        component: () => import('@/views/AutoProcessing.vue')
      },
      {
        path: 'finance',
        name: 'Finance',
        component: () => import('@/views/Finance.vue')
      },
      {
        path: 'account-management',
        name: 'AccountManagement',
        component: () => import('@/views/AccountManagement.vue')
      },
      {
        path: 'settings',
        name: 'Settings',
        component: () => import('@/views/Settings.vue')
      },
      {
        path: 'complaints',
        name: 'Complaints',
        component: () => import('@/views/Complaints.vue')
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
  routes
})

router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()
  
  // Initialize auth state from localStorage
  authStore.initializeAuth()
  
  // Public routes (login, forgot password, etc.)
  if (to.meta.requiresGuest) {
    if (authStore.isAuthenticated) {
      // If authenticated and trying to access guest routes, check if account is selected
      const selectedAccountId = localStorage.getItem('selected_account_id')
      if (!selectedAccountId) {
        next('/account-selection')
      } else {
        next('/dashboard')
      }
    } else {
      next()
    }
    return
  }
  
  // Protected routes
  if (to.meta.requiresAuth) {
    // Check if user is authenticated
    if (!authStore.isAuthenticated) {
      next('/login')
      return
    }
    
    // For account-selection page, allow access without server verification
    if (to.meta.requiresAccountSelection) {
      next()
      return
    }
    
    // Skip server verification if coming from login (fresh login)
    const isFreshLogin = from.name === 'Login'
    
    if (!isFreshLogin) {
      // Verify session with server
      try {
        const result = await authStore.getCurrentUser()
        if (!result.success) {
          authStore.logout()
          next('/login')
          return
        }
      } catch (error) {
        console.error('Error verifying user:', error)
        authStore.logout()
        next('/login')
        return
      }
    }
    
    // Check if account selection is required for dashboard access
    const selectedAccountId = localStorage.getItem('selected_account_id')
    const needsAccountSelection = !selectedAccountId && 
                                   to.name !== 'Settings' && 
                                   !to.meta.requiresAccountSelection
    
    if (needsAccountSelection) {
      next('/account-selection')
      return
    }
  }
  
  // Allow navigation
  next()
})

export default router
