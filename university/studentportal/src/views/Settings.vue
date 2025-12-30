<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Settings</h1>
        <p class="text-gray-600">Manage your account preferences and security settings</p>
      </div>
    </div>

    <!-- Settings Sections -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Account Settings -->
      <Card>
        <div class="card-header">
          <h3 class="text-lg font-semibold text-gray-900">Account Settings</h3>
        </div>
        <div class="card-body">
          <div class="space-y-4">
            <div class="flex items-center justify-between">
              <div>
                <h4 class="text-sm font-medium text-gray-900">Email Notifications</h4>
                <p class="text-sm text-gray-500">Receive email updates about your applications</p>
              </div>
              <label class="relative inline-flex items-center cursor-pointer">
                <input type="checkbox" v-model="settings.emailNotifications" class="sr-only peer">
                <div class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
              </label>
            </div>
            
            <div class="flex items-center justify-between">
              <div>
                <h4 class="text-sm font-medium text-gray-900">SMS Notifications</h4>
                <p class="text-sm text-gray-500">Receive SMS updates about important deadlines</p>
              </div>
              <label class="relative inline-flex items-center cursor-pointer">
                <input type="checkbox" v-model="settings.smsNotifications" class="sr-only peer">
                <div class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
              </label>
            </div>

            <div class="flex items-center justify-between">
              <div>
                <h4 class="text-sm font-medium text-gray-900">Two-Factor Authentication</h4>
                <p class="text-sm text-gray-500">Add an extra layer of security to your account</p>
              </div>
              <Button variant="outline" size="sm" @click="setup2FA">
                {{ settings.twoFactorEnabled ? 'Disable' : 'Enable' }}
              </Button>
            </div>
          </div>
        </div>
      </Card>

      <!-- Privacy Settings -->
      <Card>
        <div class="card-header">
          <h3 class="text-lg font-semibold text-gray-900">Privacy Settings</h3>
        </div>
        <div class="card-body">
          <div class="space-y-4">
            <div class="flex items-center justify-between">
              <div>
                <h4 class="text-sm font-medium text-gray-900">Profile Visibility</h4>
                <p class="text-sm text-gray-500">Control who can see your profile information</p>
              </div>
              <Select
                v-model="settings.profileVisibility"
                :options="visibilityOptions"
                size="sm"
                class="w-32"
              />
            </div>

            <div class="flex items-center justify-between">
              <div>
                <h4 class="text-sm font-medium text-gray-900">Data Sharing</h4>
                <p class="text-sm text-gray-500">Allow sharing of anonymized data for research</p>
              </div>
              <label class="relative inline-flex items-center cursor-pointer">
                <input type="checkbox" v-model="settings.dataSharing" class="sr-only peer">
                <div class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
              </label>
            </div>
          </div>
        </div>
      </Card>

      <!-- Security Settings -->
      <Card>
        <div class="card-header">
          <h3 class="text-lg font-semibold text-gray-900">Security</h3>
        </div>
        <div class="card-body">
          <div class="space-y-4">
            <div>
              <h4 class="text-sm font-medium text-gray-900 mb-2">Change Password</h4>
              <Button variant="outline" size="sm" @click="showChangePassword = true">
                Change Password
              </Button>
            </div>

            <div>
              <h4 class="text-sm font-medium text-gray-900 mb-2">Active Sessions</h4>
              <p class="text-sm text-gray-500 mb-2">Manage your active login sessions</p>
              <Button variant="outline" size="sm" @click="viewSessions">
                View Sessions
              </Button>
            </div>

            <div>
              <h4 class="text-sm font-medium text-gray-900 mb-2">Download Data</h4>
              <p class="text-sm text-gray-500 mb-2">Download a copy of your data</p>
              <Button variant="outline" size="sm" @click="downloadData">
                <ArrowDownTrayIcon class="h-4 w-4 mr-2" />
                Download
              </Button>
            </div>
          </div>
        </div>
      </Card>
    </div>

    <!-- Save Changes Button -->
    <div class="flex justify-end">
      <Button @click="saveSettings" variant="primary" :loading="saving">
        Save Changes
      </Button>
    </div>

    <!-- Change Password Modal -->
    <Modal :is-open="showChangePassword" @close="showChangePassword = false">
      <div class="p-6">
        <h3 class="text-lg font-semibold text-gray-900 mb-4">Change Password</h3>
        <div class="space-y-4">
          <Input
            v-model="passwordForm.currentPassword"
            type="password"
            label="Current Password"
            placeholder="Enter current password"
          />
          <Input
            v-model="passwordForm.newPassword"
            type="password"
            label="New Password"
            placeholder="Enter new password"
          />
          <Input
            v-model="passwordForm.confirmPassword"
            type="password"
            label="Confirm New Password"
            placeholder="Confirm new password"
          />
        </div>
        <div class="flex justify-end space-x-3 mt-6">
          <Button variant="outline" @click="showChangePassword = false">
            Cancel
          </Button>
          <Button variant="primary" @click="changePassword" :loading="changingPassword">
            Change Password
          </Button>
        </div>
      </div>
    </Modal>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useToast } from 'vue-toastification'
import { ArrowDownTrayIcon } from '@heroicons/vue/24/outline'

import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Modal from '@/components/ui/Modal.vue'

export default {
  name: 'Settings',
  components: {
    ArrowDownTrayIcon,
    Card,
    Button,
    Input,
    Select,
    Modal
  },
  setup() {
    const toast = useToast()

    // State
    const settings = reactive({
      emailNotifications: true,
      smsNotifications: false,
      twoFactorEnabled: false,
      profileVisibility: 'private',
      dataSharing: false
    })

    const showChangePassword = ref(false)
    const saving = ref(false)
    const changingPassword = ref(false)

    const passwordForm = reactive({
      currentPassword: '',
      newPassword: '',
      confirmPassword: ''
    })

    const visibilityOptions = [
      { value: 'public', label: 'Public' },
      { value: 'private', label: 'Private' },
      { value: 'friends', label: 'Friends Only' }
    ]

    // Methods
    const setup2FA = () => {
      toast.info('Two-factor authentication setup coming soon!')
    }

    const viewSessions = () => {
      toast.info('Session management coming soon!')
    }

    const downloadData = () => {
      toast.info('Data download feature coming soon!')
    }

    const saveSettings = async () => {
      saving.value = true
      try {
        // Simulate API call
        await new Promise(resolve => setTimeout(resolve, 1000))
        toast.success('Settings saved successfully!')
      } catch (error) {
        toast.error('Failed to save settings')
      } finally {
        saving.value = false
      }
    }

    const changePassword = async () => {
      if (passwordForm.newPassword !== passwordForm.confirmPassword) {
        toast.error('New passwords do not match')
        return
      }

      changingPassword.value = true
      try {
        // Simulate API call
        await new Promise(resolve => setTimeout(resolve, 1000))
        toast.success('Password changed successfully!')
        showChangePassword.value = false
        
        // Reset form
        passwordForm.currentPassword = ''
        passwordForm.newPassword = ''
        passwordForm.confirmPassword = ''
      } catch (error) {
        toast.error('Failed to change password')
      } finally {
        changingPassword.value = false
      }
    }

    const loadSettings = async () => {
      try {
        // Simulate loading settings from API
        await new Promise(resolve => setTimeout(resolve, 500))
      } catch (error) {
        toast.error('Failed to load settings')
      }
    }

    onMounted(() => {
      loadSettings()
    })

    return {
      settings,
      showChangePassword,
      saving,
      changingPassword,
      passwordForm,
      visibilityOptions,
      setup2FA,
      viewSessions,
      downloadData,
      saveSettings,
      changePassword
    }
  }
}
</script>
