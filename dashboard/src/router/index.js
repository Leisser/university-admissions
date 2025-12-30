import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { usePermissionStore } from '@/stores/permissions'

// Layout components
import DashboardLayout from '@/layouts/DashboardLayout.vue'
import AdminLayout from '@/layouts/AdminLayout.vue'

// Auth components
import Login from '@/views/Login.vue'

// Dashboard components
import Dashboard from '@/views/Dashboard.vue'
import AdminDashboard from '@/views/AdminDashboard.vue'
import Profile from '@/views/Profile.vue'
import Settings from '@/views/Settings.vue'

// Admin components
import UserManagement from '@/views/admin/UserManagement.vue'
import StudentManagement from '@/views/admin/StudentManagement.vue'
import AdmissionManagement from '@/views/admin/AdmissionManagement.vue'
import FinancialManagement from '@/views/admin/FinancialManagement.vue'
import AcademicManagement from '@/views/admin/AcademicManagement.vue'
import Reports from '@/views/admin/Reports.vue'
import SystemSettings from '@/views/admin/SystemSettings.vue'

// Finance components
import FinanceDashboard from '@/views/finance/FinanceDashboard.vue'
import FeeStructures from '@/views/finance/FeeStructures.vue'
import Invoices from '@/views/finance/Invoices.vue'
import Payments from '@/views/finance/Payments.vue'
import FinancialAid from '@/views/finance/FinancialAid.vue'
import PaymentPlans from '@/views/finance/PaymentPlans.vue'
import Refunds from '@/views/finance/Refunds.vue'
import FinanceReports from '@/views/finance/FinanceReports.vue'

const routes = [
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { 
      title: 'Login',
      requiresAuth: false
    }
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: Dashboard,
    meta: { 
      layout: DashboardLayout,
      requiresAuth: true,
      title: 'Dashboard'
    }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: Profile,
    meta: { 
      layout: DashboardLayout,
      requiresAuth: true,
      title: 'Profile'
    }
  },
  {
    path: '/settings',
    name: 'Settings',
    component: Settings,
    meta: { 
      layout: DashboardLayout,
      requiresAuth: true,
      title: 'Settings'
    }
  },
  // Admin routes
  {
    path: '/admin',
    name: 'AdminDashboard',
    component: AdminDashboard,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresRole: 'staff',
      title: 'Admin Dashboard'
    }
  },
  {
    path: '/admin/users',
    name: 'UserManagement',
    component: UserManagement,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresRole: 'staff',
      requiresPermission: 'users.view',
      title: 'User Management'
    }
  },
  {
    path: '/admin/students',
    name: 'StudentManagement',
    component: StudentManagement,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresRole: 'staff',
      requiresPermission: 'students.view',
      title: 'Student Management'
    }
  },
  {
    path: '/admin/admissions',
    name: 'AdmissionManagement',
    component: AdmissionManagement,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresRole: 'staff',
      requiresPermission: 'admissions.view',
      title: 'Admission Management'
    }
  },
  {
    path: '/admin/finance',
    name: 'FinancialManagement',
    component: FinancialManagement,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresRole: 'staff',
      requiresPermission: 'finance.view',
      title: 'Financial Management'
    }
  },
  {
    path: '/admin/academic',
    name: 'AcademicManagement',
    component: AcademicManagement,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresRole: 'staff',
      requiresPermission: 'academic.view',
      title: 'Academic Management'
    }
  },
  {
    path: '/admin/reports',
    name: 'Reports',
    component: Reports,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresRole: 'staff',
      requiresPermission: 'reports.view',
      title: 'Reports & Analytics'
    }
  },
  {
    path: '/admin/settings',
    name: 'SystemSettings',
    component: SystemSettings,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresRole: 'staff',
      requiresPermission: 'settings.view',
      title: 'System Settings'
    }
  },
  // Finance routes
  {
    path: '/finance',
    name: 'FinanceDashboard',
    component: FinanceDashboard,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresPermission: 'finance.view',
      title: 'Financial Dashboard'
    }
  },
  {
    path: '/finance/fee-structures',
    name: 'FeeStructures',
    component: FeeStructures,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresPermission: 'fee_structures.view',
      title: 'Fee Structures'
    }
  },
  {
    path: '/finance/invoices',
    name: 'Invoices',
    component: Invoices,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresPermission: 'invoices.view',
      title: 'Invoices'
    }
  },
  {
    path: '/finance/payments',
    name: 'Payments',
    component: Payments,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresPermission: 'payments.view',
      title: 'Payments'
    }
  },
  {
    path: '/finance/financial-aid',
    name: 'FinancialAid',
    component: FinancialAid,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresPermission: 'financial_aid.view',
      title: 'Financial Aid'
    }
  },
  {
    path: '/finance/payment-plans',
    name: 'PaymentPlans',
    component: PaymentPlans,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresPermission: 'payment_plans.view',
      title: 'Payment Plans'
    }
  },
  {
    path: '/finance/refunds',
    name: 'Refunds',
    component: Refunds,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresPermission: 'refunds.view',
      title: 'Refunds'
    }
  },
  {
    path: '/finance/reports',
    name: 'FinanceReports',
    component: FinanceReports,
    meta: { 
      layout: AdminLayout,
      requiresAuth: true,
      requiresPermission: 'reports.view',
      title: 'Financial Reports'
    }
  },
  // Catch all route
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    redirect: '/dashboard'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guards
router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()
  const permissionStore = usePermissionStore()

  // Check if route requires authentication
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/login')
    return
  }

  // Check role requirements
  if (to.meta.requiresRole && authStore.isAuthenticated) {
    const hasRole = permissionStore.checkRole(to.meta.requiresRole)
    if (!hasRole) {
      next('/dashboard')
      return
    }
  }

  // Check permission requirements
  if (to.meta.requiresPermission && authStore.isAuthenticated) {
    const hasPermission = permissionStore.checkPermission(to.meta.requiresPermission)
    if (!hasPermission) {
      next('/dashboard')
      return
    }
  }

  // Set page title
  if (to.meta.title) {
    document.title = `${to.meta.title} - University Management System`
  }

  next()
})

export default router
