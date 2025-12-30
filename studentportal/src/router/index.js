import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { usePermissionStore } from '@/stores/permissions'

// Layout components
import StudentLayout from '@/layouts/StudentLayout.vue'

// Auth components
import Login from '@/views/Login.vue'

// Student components
import StudentPortal from '@/views/StudentPortal.vue'
import StudentFinance from '@/views/StudentFinance.vue'
import StudentAcademic from '@/views/StudentAcademic.vue'
import StudentCourses from '@/views/StudentCourses.vue'
import StudentGrades from '@/views/StudentGrades.vue'
import StudentComplaints from '@/views/StudentComplaints.vue'

const routes = [
  {
    path: '/',
    redirect: '/portal'
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: {
      title: 'Student Login',
      requiresAuth: false
    }
  },
  {
    path: '/portal',
    name: 'StudentPortal',
    component: StudentPortal,
    meta: {
      layout: StudentLayout,
      requiresAuth: true,
      requiresRole: 'student',
      title: 'Student Portal'
    }
  },
  {
    path: '/finance',
    name: 'StudentFinance',
    component: StudentFinance,
    meta: {
      layout: StudentLayout,
      requiresAuth: true,
      requiresRole: 'student',
      title: 'Student Finance'
    }
  },
  {
    path: '/academic',
    name: 'StudentAcademic',
    component: StudentAcademic,
    meta: {
      layout: StudentLayout,
      requiresAuth: true,
      requiresRole: 'student',
      title: 'Academic Records'
    }
  },
  {
    path: '/courses',
    name: 'StudentCourses',
    component: StudentCourses,
    meta: {
      layout: StudentLayout,
      requiresAuth: true,
      requiresRole: 'student',
      title: 'My Courses'
    }
  },
  {
    path: '/grades',
    name: 'StudentGrades',
    component: StudentGrades,
    meta: {
      layout: StudentLayout,
      requiresAuth: true,
      requiresRole: 'student',
      title: 'Grades & GPA'
    }
  },
  {
    path: '/complaints',
    name: 'StudentComplaints',
    component: StudentComplaints,
    meta: {
      layout: StudentLayout,
      requiresAuth: true,
      requiresRole: 'student',
      title: 'Complaints'
    }
  },
  // Catch all route
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    redirect: '/portal'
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
      next('/portal')
      return
    }
  }

  // Set page title
  if (to.meta.title) {
    document.title = `${to.meta.title} - Student Portal`
  }

  next()
})

export default router
