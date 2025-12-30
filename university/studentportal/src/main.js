import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { DefaultApolloClient } from '@vue/apollo-composable'
import Toast from 'vue-toastification'
import 'vue-toastification/dist/index.css'

import App from './App.vue'
import router from './router'
import apolloClient from './services/graphql'
import './style.css'

const app = createApp(App)

// Pinia store
const pinia = createPinia()
app.use(pinia)

// Router
app.use(router)

// Apollo Client
app.provide(DefaultApolloClient, apolloClient)

// Toast notifications
app.use(Toast, {
  position: 'top-right',
  timeout: 5000,
  closeOnClick: true,
  pauseOnFocusLoss: true,
  pauseOnHover: true,
  draggable: true,
  draggablePercent: 0.6,
  showCloseButtonOnHover: false,
  hideProgressBar: false,
  closeButton: 'button',
  icon: true,
  rtl: false
})

// Initialize authentication after Pinia is set up
import { useAuthStore } from '@/stores/auth'

// Initialize auth and mount app
const initializeApp = async () => {
  const authStore = useAuthStore()
  
  try {
    // Initialize authentication
    await authStore.initializeAuth()
  } catch (error) {
    console.error('Failed to initialize authentication:', error)
  }
  
  // Mount the app
  app.mount('#app')
  
  // Set up activity tracking
  setupActivityTracking(authStore)
}

// Set up activity tracking to extend sessions
const setupActivityTracking = (authStore) => {
  let activityTimeout
  
  const resetActivityTimeout = () => {
    clearTimeout(activityTimeout)
    activityTimeout = setTimeout(() => {
      authStore.checkSessionExpiry()
    }, 5 * 60 * 1000) // Check every 5 minutes
  }
  
  // Track user activity
  const activityEvents = ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart', 'click']
  
  activityEvents.forEach(event => {
    document.addEventListener(event, () => {
      authStore.extendSession()
      resetActivityTimeout()
    }, true)
  })
  
  // Check session on page visibility change
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) {
      authStore.checkSessionExpiry()
    }
  })
  
  // Initial timeout setup
  resetActivityTimeout()
}

// Start the app
initializeApp()
