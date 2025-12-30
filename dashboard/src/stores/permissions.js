import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useAuthStore } from './auth'

export const usePermissionStore = defineStore('permissions', () => {
  // State
  const permissions = ref([])
  const roles = ref([])
  const isLoading = ref(false)

  // Getters
  const hasPermission = computed(() => {
    return (permission) => {
      const authStore = useAuthStore()
      if (!authStore.userPermissions) return false
      return authStore.userPermissions.some(p => p.name === permission)
    }
  })

  const hasRole = computed(() => {
    return (role) => {
      const authStore = useAuthStore()
      if (!authStore.userRoles) return false
      return authStore.userRoles.some(r => r.name === role)
    }
  })

  const hasAnyPermission = computed(() => {
    return (permissionList) => {
      const authStore = useAuthStore()
      if (!authStore.userPermissions) return false
      return permissionList.some(permission => 
        authStore.userPermissions.some(p => p.name === permission)
      )
    }
  })

  const hasAllPermissions = computed(() => {
    return (permissionList) => {
      const authStore = useAuthStore()
      if (!authStore.userPermissions) return false
      return permissionList.every(permission => 
        authStore.userPermissions.some(p => p.name === permission)
      )
    }
  })

  const canAccessModule = computed(() => {
    return (module) => {
      const modulePermissions = {
        'dashboard': ['dashboard.view'],
        'users': ['users.view', 'users.manage'],
        'accounts': ['accounts.view', 'accounts.manage'],
        'roles': ['roles.view', 'roles.manage'],
        'permissions': ['permissions.view', 'permissions.manage'],
        'universities': ['university.view', 'university.manage'],
        'admissions': ['admissions.view', 'admissions.manage'],
        'programs': ['programs.view', 'programs.manage'],
        'intakes': ['intakes.view', 'intakes.manage'],
        'applications': ['applications.view', 'applications.manage'],
        'finance': ['finance.view', 'finance.manage'],
        'fee_structures': ['fee_structures.view', 'fee_structures.manage'],
        'invoices': ['invoices.view', 'invoices.manage'],
        'payments': ['payments.view', 'payments.manage'],
        'financial_aid': ['financial_aid.view', 'financial_aid.manage'],
        'payment_plans': ['payment_plans.view', 'payment_plans.manage'],
        'refunds': ['refunds.view', 'refunds.manage'],
        'reports': ['reports.view', 'reports.manage'],
        'student_portal': ['student.portal'],
        'academic': ['academic.view', 'academic.manage'],
        'courses': ['courses.view', 'courses.manage'],
        'grades': ['grades.view', 'grades.manage'],
        'transcripts': ['transcripts.view', 'transcripts.manage'],
        'library': ['library.view', 'library.manage'],
        'hostel': ['hostel.view', 'hostel.manage'],
        'events': ['events.view', 'events.manage'],
        'announcements': ['announcements.view', 'announcements.manage'],
        'settings': ['settings.view', 'settings.manage']
      }

      const requiredPermissions = modulePermissions[module] || []
      if (requiredPermissions.length === 0) return true

      return hasAnyPermission.value(requiredPermissions)
    }
  })

  const canPerformAction = computed(() => {
    return (action, resource) => {
      const actionPermissions = {
        'create': `${resource}.create`,
        'read': `${resource}.view`,
        'update': `${resource}.edit`,
        'delete': `${resource}.delete`,
        'approve': `${resource}.approve`,
        'reject': `${resource}.reject`,
        'export': `${resource}.export`,
        'import': `${resource}.import`
      }

      const permission = actionPermissions[action]
      if (!permission) return false

      return hasPermission.value(permission)
    }
  })

  const getAccessibleModules = computed(() => {
    const allModules = [
      'dashboard', 'users', 'accounts', 'roles', 'permissions', 'universities',
      'admissions', 'programs', 'intakes', 'applications', 'finance',
      'fee_structures', 'invoices', 'payments', 'financial_aid', 'payment_plans',
      'refunds', 'reports', 'student_portal', 'academic', 'courses', 'grades',
      'transcripts', 'library', 'hostel', 'events', 'announcements', 'settings'
    ]

    return allModules.filter(module => canAccessModule.value(module))
  })

  const getDashboardModules = computed(() => {
    const authStore = useAuthStore()
    const accountType = authStore.activeAccount?.account_type

    const moduleConfig = {
      'student': [
        { name: 'student_portal', label: 'Student Portal', icon: 'User', route: '/student' },
        { name: 'academic', label: 'Academic Records', icon: 'Document', route: '/student/academic' },
        { name: 'finance', label: 'Financial Portal', icon: 'Money', route: '/student/finance' },
        { name: 'courses', label: 'My Courses', icon: 'Reading', route: '/student/courses' },
        { name: 'grades', label: 'Grades & GPA', icon: 'Trophy', route: '/student/grades' },
        { name: 'library', label: 'Library', icon: 'Collection', route: '/student/library' },
        { name: 'hostel', label: 'Hostel', icon: 'House', route: '/student/hostel' },
        { name: 'events', label: 'Events', icon: 'Calendar', route: '/student/events' }
      ],
      'staff': [
        { name: 'dashboard', label: 'Admin Dashboard', icon: 'Monitor', route: '/admin' },
        { name: 'users', label: 'User Management', icon: 'User', route: '/admin/users' },
        { name: 'students', label: 'Student Management', icon: 'UserFilled', route: '/admin/students' },
        { name: 'admissions', label: 'Admissions', icon: 'Document', route: '/admin/admissions' },
        { name: 'finance', label: 'Financial Management', icon: 'Money', route: '/admin/finance' },
        { name: 'academic', label: 'Academic Management', icon: 'Reading', route: '/admin/academic' },
        { name: 'reports', label: 'Reports & Analytics', icon: 'DataAnalysis', route: '/admin/reports' },
        { name: 'settings', label: 'System Settings', icon: 'Setting', route: '/admin/settings' }
      ],
      'applicant': [
        { name: 'applications', label: 'My Applications', icon: 'Document', route: '/applicant/applications' },
        { name: 'programs', label: 'Available Programs', icon: 'Reading', route: '/applicant/programs' },
        { name: 'admissions', label: 'Admission Status', icon: 'Trophy', route: '/applicant/status' }
      ],
      'parent': [
        { name: 'student_portal', label: 'Student Portal', icon: 'User', route: '/parent/student' },
        { name: 'finance', label: 'Financial Information', icon: 'Money', route: '/parent/finance' },
        { name: 'academic', label: 'Academic Progress', icon: 'Document', route: '/parent/academic' }
      ],
      'alumni': [
        { name: 'transcripts', label: 'Transcripts', icon: 'Document', route: '/alumni/transcripts' },
        { name: 'certificates', label: 'Certificates', icon: 'Trophy', route: '/alumni/certificates' },
        { name: 'events', label: 'Alumni Events', icon: 'Calendar', route: '/alumni/events' }
      ]
    }

    const modules = moduleConfig[accountType] || []
    return modules.filter(module => canAccessModule.value(module.name))
  })

  // Actions
  const loadUserPermissions = async () => {
    const authStore = useAuthStore()
    if (!authStore.isAuthenticated) return

    isLoading.value = true
    try {
      // Permissions are already loaded with the user data
      // This method can be used to refresh permissions if needed
      await authStore.fetchCurrentUser()
    } catch (error) {
      console.error('Failed to load permissions:', error)
    } finally {
      isLoading.value = false
    }
  }

  const checkPermission = (permission) => {
    return hasPermission.value(permission)
  }

  const checkRole = (role) => {
    return hasRole.value(role)
  }

  const checkModuleAccess = (module) => {
    return canAccessModule.value(module)
  }

  const checkActionPermission = (action, resource) => {
    return canPerformAction.value(action, resource)
  }

  return {
    // State
    permissions,
    roles,
    isLoading,
    
    // Getters
    hasPermission,
    hasRole,
    hasAnyPermission,
    hasAllPermissions,
    canAccessModule,
    canPerformAction,
    getAccessibleModules,
    getDashboardModules,
    
    // Actions
    loadUserPermissions,
    checkPermission,
    checkRole,
    checkModuleAccess,
    checkActionPermission
  }
})
