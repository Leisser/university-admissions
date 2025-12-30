<template>
  <div class="relative">
    <!-- Notification Bell -->
    <button
      @click="toggleNotifications"
      class="relative p-2 text-gray-400 hover:text-gray-600 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 rounded-lg transition-colors duration-200"
    >
      <BellIcon class="h-6 w-6" />
      <span
        v-if="unreadCount > 0"
        class="absolute -top-1 -right-1 h-5 w-5 bg-red-500 text-white text-xs rounded-full flex items-center justify-center"
      >
        {{ unreadCount > 99 ? '99+' : unreadCount }}
      </span>
    </button>

    <!-- Notification Dropdown -->
    <div
      v-if="isOpen"
      class="absolute right-0 mt-2 w-80 bg-white rounded-lg shadow-lg ring-1 ring-black ring-opacity-5 z-50"
    >
      <div class="p-4 border-b border-gray-200">
        <div class="flex items-center justify-between">
          <h3 class="text-lg font-semibold text-gray-900">Notifications</h3>
          <div class="flex items-center space-x-2">
            <button
              v-if="unreadCount > 0"
              @click="markAllAsRead"
              class="text-sm text-primary-600 hover:text-primary-700"
            >
              Mark all read
            </button>
            <button
              @click="clearAll"
              class="text-sm text-gray-500 hover:text-gray-700"
            >
              Clear all
            </button>
          </div>
        </div>
      </div>

      <div class="max-h-96 overflow-y-auto">
        <div v-if="notifications.length === 0" class="p-4 text-center text-gray-500">
          <BellIcon class="h-8 w-8 mx-auto mb-2 text-gray-400" />
          <p>No notifications</p>
        </div>

        <div v-else class="divide-y divide-gray-200">
          <div
            v-for="notification in notifications"
            :key="notification.id"
            :class="[
              'p-4 hover:bg-gray-50 cursor-pointer transition-colors duration-200',
              !notification.read ? 'bg-blue-50' : ''
            ]"
            @click="handleNotificationClick(notification)"
          >
            <div class="flex items-start space-x-3">
              <div class="flex-shrink-0">
                <div :class="[
                  'h-8 w-8 rounded-full flex items-center justify-center',
                  getNotificationIconClass(notification.type)
                ]">
                  <component :is="getNotificationIcon(notification.type)" class="h-4 w-4 text-white" />
                </div>
              </div>
              <div class="flex-1 min-w-0">
                <div class="flex items-center justify-between">
                  <h4 class="text-sm font-medium text-gray-900 truncate">
                    {{ notification.title }}
                  </h4>
                  <div class="flex items-center space-x-2">
                    <span class="text-xs text-gray-500">
                      {{ formatTime(notification.created_at) }}
                    </span>
                    <div
                      v-if="!notification.read"
                      class="h-2 w-2 bg-primary-500 rounded-full"
                    ></div>
                  </div>
                </div>
                <p class="text-sm text-gray-600 mt-1 line-clamp-2">
                  {{ notification.message }}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-if="notifications.length > 0" class="p-4 border-t border-gray-200">
        <button
          @click="viewAllNotifications"
          class="w-full text-center text-sm text-primary-600 hover:text-primary-700 font-medium"
        >
          View all notifications
        </button>
      </div>
    </div>

    <!-- Backdrop -->
    <div
      v-if="isOpen"
      class="fixed inset-0 z-40"
      @click="closeNotifications"
    />
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import {
  BellIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon,
  XCircleIcon,
  InformationCircleIcon,
  AcademicCapIcon,
  CurrencyDollarIcon,
  CogIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'NotificationCenter',
  components: {
    BellIcon,
    CheckCircleIcon,
    ExclamationTriangleIcon,
    XCircleIcon,
    InformationCircleIcon,
    AcademicCapIcon,
    CurrencyDollarIcon,
    CogIcon
  },
  props: {
    notifications: {
      type: Array,
      default: () => []
    }
  },
  emits: ['notification-click', 'mark-all-read', 'clear-all', 'view-all'],
  setup(props, { emit }) {
    const isOpen = ref(false)

    const unreadCount = computed(() => {
      return props.notifications.filter(n => !n.read).length
    })

    const getNotificationIcon = (type) => {
      const icons = {
        application: CheckCircleIcon,
        payment: CurrencyDollarIcon,
        academic: AcademicCapIcon,
        system: CogIcon,
        announcement: InformationCircleIcon,
        success: CheckCircleIcon,
        warning: ExclamationTriangleIcon,
        error: XCircleIcon
      }
      return icons[type] || InformationCircleIcon
    }

    const getNotificationIconClass = (type) => {
      const classes = {
        application: 'bg-primary-500',
        payment: 'bg-success-500',
        academic: 'bg-primary-500',
        system: 'bg-gray-500',
        announcement: 'bg-info-500',
        success: 'bg-success-500',
        warning: 'bg-warning-500',
        error: 'bg-error-500'
      }
      return classes[type] || 'bg-gray-500'
    }

    const toggleNotifications = () => {
      isOpen.value = !isOpen.value
    }

    const closeNotifications = () => {
      isOpen.value = false
    }

    const handleNotificationClick = (notification) => {
      if (!notification.read) {
        notification.read = true
      }
      emit('notification-click', notification)
      closeNotifications()
    }

    const markAllAsRead = () => {
      emit('mark-all-read')
    }

    const clearAll = () => {
      emit('clear-all')
    }

    const viewAllNotifications = () => {
      emit('view-all')
      closeNotifications()
    }

    const formatTime = (date) => {
      const now = new Date()
      const notificationDate = new Date(date)
      const diffInMinutes = Math.floor((now - notificationDate) / (1000 * 60))

      if (diffInMinutes < 1) return 'Just now'
      if (diffInMinutes < 60) return `${diffInMinutes}m ago`
      if (diffInMinutes < 1440) return `${Math.floor(diffInMinutes / 60)}h ago`
      if (diffInMinutes < 10080) return `${Math.floor(diffInMinutes / 1440)}d ago`
      
      return notificationDate.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric'
      })
    }

    const handleEscape = (event) => {
      if (event.key === 'Escape') {
        closeNotifications()
      }
    }

    onMounted(() => {
      document.addEventListener('keydown', handleEscape)
    })

    onUnmounted(() => {
      document.removeEventListener('keydown', handleEscape)
    })

    return {
      isOpen,
      unreadCount,
      getNotificationIcon,
      getNotificationIconClass,
      toggleNotifications,
      closeNotifications,
      handleNotificationClick,
      markAllAsRead,
      clearAll,
      viewAllNotifications,
      formatTime
    }
  }
}
</script>