<template>
  <div class="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 p-6">
    <div class="max-w-7xl mx-auto space-y-6">
      <!-- Header -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">Notifications</h1>
          <p class="text-gray-600 mt-1">Stay updated with important announcements and updates</p>
        </div>
        <div class="flex items-center space-x-3">
          <button
            @click="markAllAsRead"
            :disabled="unreadCount === 0"
            class="px-4 py-2 bg-white border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
          >
            <CheckIcon class="h-5 w-5" />
            <span>Mark All Read</span>
          </button>
        </div>
      </div>

      <!-- Stats Cards -->
      <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div class="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm font-medium text-gray-600">Total</p>
              <p class="text-2xl font-bold text-gray-900 mt-1">{{ totalCount }}</p>
            </div>
            <div class="p-3 bg-blue-100 rounded-lg">
              <BellIcon class="h-6 w-6 text-blue-600" />
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm font-medium text-gray-600">Unread</p>
              <p class="text-2xl font-bold text-indigo-600 mt-1">{{ unreadCount }}</p>
            </div>
            <div class="p-3 bg-indigo-100 rounded-lg">
              <ExclamationTriangleIcon class="h-6 w-6 text-indigo-600" />
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm font-medium text-gray-600">Application</p>
              <p class="text-2xl font-bold text-green-600 mt-1">{{ applicationCount }}</p>
            </div>
            <div class="p-3 bg-green-100 rounded-lg">
              <DocumentTextIcon class="h-6 w-6 text-green-600" />
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm font-medium text-gray-600">Academic</p>
              <p class="text-2xl font-bold text-purple-600 mt-1">{{ academicCount }}</p>
            </div>
            <div class="p-3 bg-purple-100 rounded-lg">
              <AcademicCapIcon class="h-6 w-6 text-purple-600" />
            </div>
          </div>
        </div>
      </div>

      <!-- Filters -->
      <div class="bg-white rounded-xl shadow-sm p-4 border border-gray-200">
        <div class="flex items-center space-x-2 overflow-x-auto">
          <button
            v-for="filter in filters"
            :key="filter.key"
            @click="activeFilter = filter.key"
            :class="[
              'px-4 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-colors',
              activeFilter === filter.key
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            ]"
          >
            {{ filter.label }}
            <span v-if="filter.count > 0" class="ml-2 px-2 py-0.5 bg-white/20 rounded-full text-xs">
              {{ filter.count }}
            </span>
          </button>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="bg-white rounded-xl shadow-sm p-12 border border-gray-200">
        <div class="flex flex-col items-center justify-center">
          <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
          <p class="mt-4 text-gray-600">Loading notifications...</p>
        </div>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="bg-white rounded-xl shadow-sm p-12 border border-red-200">
        <div class="flex flex-col items-center justify-center text-center">
          <ExclamationTriangleIcon class="h-12 w-12 text-red-500 mb-4" />
          <h3 class="text-lg font-semibold text-gray-900 mb-2">Failed to Load Notifications</h3>
          <p class="text-gray-600 mb-4">{{ error.message }}</p>
          <button
            @click="refetch"
            class="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
          >
            Try Again
          </button>
        </div>
      </div>

      <!-- Notifications List -->
      <div v-else-if="filteredNotifications.length > 0" class="space-y-4">
        <div
          v-for="notification in filteredNotifications"
          :key="notification.id"
          :class="[
            'bg-white rounded-xl shadow-sm p-6 border transition-all duration-200 hover:shadow-md',
            !notification.read ? 'border-l-4 border-l-indigo-500' : 'border-gray-200'
          ]"
        >
          <div class="flex items-start justify-between">
            <div class="flex items-start space-x-4 flex-1">
              <div :class="[
                'p-3 rounded-lg',
                getNotificationIconBg(notification)
              ]">
                <component :is="getNotificationIcon(notification)" :class="[
                  'h-6 w-6',
                  getNotificationIconColor(notification)
                ]" />
              </div>

              <div class="flex-1">
                <div class="flex items-center space-x-2 mb-1">
                  <h3 class="text-lg font-semibold text-gray-900">{{ notification.title || notification.subject }}</h3>
                  <span v-if="!notification.read" class="px-2 py-1 bg-indigo-100 text-indigo-700 text-xs font-medium rounded-full">
                    New
                  </span>
                </div>

                <p class="text-gray-700 mb-3">{{ notification.message }}</p>

                <div class="flex items-center space-x-4 text-sm text-gray-500">
                  <span class="flex items-center space-x-1">
                    <CalendarIcon class="h-4 w-4" />
                    <span>{{ formatDate(notification.createdAt) }}</span>
                  </span>
                  <span class="px-2 py-1 bg-gray-100 rounded-full text-xs font-medium">
                    {{ getNotificationCategory(notification) }}
                  </span>
                  <span v-if="notification.deliveryStatus" :class="[
                    'px-2 py-1 rounded-full text-xs font-medium',
                    notification.deliveryStatus === 'delivered' ? 'bg-green-100 text-green-700' :
                    notification.deliveryStatus === 'sent' ? 'bg-blue-100 text-blue-700' :
                    notification.deliveryStatus === 'failed' ? 'bg-red-100 text-red-700' :
                    'bg-gray-100 text-gray-700'
                  ]">
                    {{ notification.deliveryStatus }}
                  </span>
                </div>
              </div>
            </div>

            <div class="flex items-center space-x-2 ml-4">
              <button
                v-if="!notification.read"
                @click="markAsRead(notification)"
                class="p-2 text-gray-400 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg transition-colors"
                title="Mark as read"
              >
                <CheckIcon class="h-5 w-5" />
              </button>
              <button
                @click="deleteNotification(notification)"
                class="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                title="Delete"
              >
                <TrashIcon class="h-5 w-5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="bg-white rounded-xl shadow-sm p-12 border border-gray-200">
        <div class="flex flex-col items-center justify-center text-center">
          <BellIcon class="h-16 w-16 text-gray-400 mb-4" />
          <h3 class="text-lg font-semibold text-gray-900 mb-2">No Notifications</h3>
          <p class="text-gray-600">You're all caught up! No new notifications at this time.</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { useQuery } from '@vue/apollo-composable'
import { useToast } from 'vue-toastification'
import {
  BellIcon,
  CheckIcon,
  TrashIcon,
  ExclamationTriangleIcon,
  InformationCircleIcon,
  CheckCircleIcon,
  XCircleIcon,
  DocumentTextIcon,
  AcademicCapIcon,
  CalendarIcon,
} from '@heroicons/vue/24/outline'
import {
  GET_MY_APPLICATION_NOTIFICATIONS,
  GET_MY_ENROLLMENT_NOTIFICATIONS,
} from '@/graphql/queries'

export default {
  name: 'Notifications',
  components: {
    BellIcon,
    CheckIcon,
    TrashIcon,
    ExclamationTriangleIcon,
    InformationCircleIcon,
    CheckCircleIcon,
    XCircleIcon,
    DocumentTextIcon,
    AcademicCapIcon,
    CalendarIcon,
  },
  setup() {
    const toast = useToast()

    // State
    const activeFilter = ref('all')

    // GraphQL Queries
    const { result: appNotificationsResult, loading: appLoading, error: appError, refetch: refetchApp } = useQuery(
      GET_MY_APPLICATION_NOTIFICATIONS,
      null,
      { fetchPolicy: 'cache-and-network' }
    )

    const { result: enrollNotificationsResult, loading: enrollLoading, error: enrollError, refetch: refetchEnroll } = useQuery(
      GET_MY_ENROLLMENT_NOTIFICATIONS,
      null,
      { fetchPolicy: 'cache-and-network' }
    )

    // Computed
    const loading = computed(() => appLoading.value || enrollLoading.value)
    const error = computed(() => appError.value || enrollError.value)

    const applicationNotifications = computed(() => {
      const notifications = appNotificationsResult.value?.myApplicationNotifications || []
      return notifications.map(n => ({
        ...n,
        read: n.deliveryStatus === 'delivered',
        type: getTypeFromNotificationType(n.notificationType),
        title: n.subject,
        category: 'Application'
      }))
    })

    const enrollmentNotifications = computed(() => {
      const notifications = enrollNotificationsResult.value?.myEnrollmentNotifications || []
      return notifications.map(n => ({
        ...n,
        read: n.isSent,
        type: getTypeFromNotificationType(n.notificationType),
        category: 'Academic'
      }))
    })

    const allNotifications = computed(() => {
      const all = [...applicationNotifications.value, ...enrollmentNotifications.value]
      return all.sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt))
    })

    const filteredNotifications = computed(() => {
      let filtered = allNotifications.value

      if (activeFilter.value === 'unread') {
        filtered = filtered.filter(n => !n.read)
      } else if (activeFilter.value === 'application') {
        filtered = filtered.filter(n => n.category === 'Application')
      } else if (activeFilter.value === 'academic') {
        filtered = filtered.filter(n => n.category === 'Academic')
      }

      return filtered
    })

    const totalCount = computed(() => allNotifications.value.length)
    const unreadCount = computed(() => allNotifications.value.filter(n => !n.read).length)
    const applicationCount = computed(() => applicationNotifications.value.length)
    const academicCount = computed(() => enrollmentNotifications.value.length)

    const filters = computed(() => [
      { key: 'all', label: 'All', count: totalCount.value },
      { key: 'unread', label: 'Unread', count: unreadCount.value },
      { key: 'application', label: 'Application', count: applicationCount.value },
      { key: 'academic', label: 'Academic', count: academicCount.value },
    ])

    // Methods
    const getTypeFromNotificationType = (notificationType) => {
      const typeMap = {
        'status_change': 'info',
        'deadline_reminder': 'warning',
        'document_request': 'warning',
        'payment_reminder': 'warning',
        'interview_scheduled': 'info',
        'acceptance': 'success',
        'rejection': 'error',
        'waitlist': 'info',
        'enrollment': 'success',
        'enrollment_created': 'success',
        'document_required': 'warning',
        'requirement_pending': 'warning',
        'enrollment_completed': 'success',
        'enrollment_activated': 'success',
        'academic_standing_change': 'info',
        'graduation_eligible': 'success',
        'enrollment_suspended': 'error',
        'enrollment_withdrawn': 'error',
      }
      return typeMap[notificationType] || 'info'
    }

    const getNotificationIcon = (notification) => {
      const icons = {
        'success': CheckCircleIcon,
        'warning': ExclamationTriangleIcon,
        'error': XCircleIcon,
        'info': InformationCircleIcon
      }
      return icons[notification.type] || BellIcon
    }

    const getNotificationIconBg = (notification) => {
      const backgrounds = {
        'success': 'bg-green-100',
        'warning': 'bg-yellow-100',
        'error': 'bg-red-100',
        'info': 'bg-blue-100'
      }
      return backgrounds[notification.type] || 'bg-gray-100'
    }

    const getNotificationIconColor = (notification) => {
      const colors = {
        'success': 'text-green-600',
        'warning': 'text-yellow-600',
        'error': 'text-red-600',
        'info': 'text-blue-600'
      }
      return colors[notification.type] || 'text-gray-600'
    }

    const getNotificationCategory = (notification) => {
      return notification.category || 'General'
    }

    const formatDate = (date) => {
      if (!date) return 'N/A'
      const now = new Date()
      const notifDate = new Date(date)
      const diff = now - notifDate
      const days = Math.floor(diff / (1000 * 60 * 60 * 24))
      const hours = Math.floor(diff / (1000 * 60 * 60))
      const minutes = Math.floor(diff / (1000 * 60))

      if (days > 0) {
        return `${days} day${days > 1 ? 's' : ''} ago`
      } else if (hours > 0) {
        return `${hours} hour${hours > 1 ? 's' : ''} ago`
      } else if (minutes > 0) {
        return `${minutes} minute${minutes > 1 ? 's' : ''} ago`
      } else {
        return 'Just now'
      }
    }

    const markAsRead = (notification) => {
      // In a real implementation, this would call a mutation
      notification.read = true
      toast.success('Notification marked as read')
    }

    const markAllAsRead = () => {
      // In a real implementation, this would call a mutation
      allNotifications.value.forEach(n => n.read = true)
      toast.success('All notifications marked as read')
    }

    const deleteNotification = (notification) => {
      // In a real implementation, this would call a mutation
      toast.success('Notification deleted')
    }

    const refetch = () => {
      refetchApp()
      refetchEnroll()
    }

    return {
      loading,
      error,
      activeFilter,
      filters,
      filteredNotifications,
      totalCount,
      unreadCount,
      applicationCount,
      academicCount,
      getNotificationIcon,
      getNotificationIconBg,
      getNotificationIconColor,
      getNotificationCategory,
      formatDate,
      markAsRead,
      markAllAsRead,
      deleteNotification,
      refetch,
    }
  }
}
</script>

