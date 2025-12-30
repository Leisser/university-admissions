<template>
    <div class="max-w-4xl mx-auto space-y-6">
      <!-- Header -->
      <div class="text-center">
        <h1 class="text-3xl font-bold text-gray-900">Profile</h1>
        <p class="text-gray-600 mt-2">Manage your personal information and account settings</p>
      </div>

      <!-- Profile Overview -->
      <Card>
        <div class="p-6">
          <div class="flex items-center space-x-6">
            <div class="relative">
              <div class="h-24 w-24 bg-primary-100 rounded-full flex items-center justify-center">
                <span class="text-2xl font-bold text-primary-700">
                  {{ userInitials }}
                </span>
              </div>
              <button
                class="absolute bottom-0 right-0 h-8 w-8 bg-primary-600 rounded-full flex items-center justify-center text-white hover:bg-primary-700 transition-colors duration-200"
                @click="showAvatarModal = true"
              >
                <CameraIcon class="h-4 w-4" />
              </button>
            </div>
            
            <div class="flex-1">
              <h2 class="text-2xl font-bold text-gray-900">{{ userFullName }}</h2>
              <p class="text-gray-600">{{ activeAccount?.university?.name }}</p>
              <p class="text-sm text-gray-500">{{ activeAccount?.account_type }}</p>
            </div>
            
            <div class="text-right">
              <Badge variant="success">Active</Badge>
              <p class="text-sm text-gray-500 mt-1">Member since {{ formatDate(user?.date_joined) }}</p>
            </div>
          </div>
        </div>
      </Card>

      <!-- Account Information -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <!-- Personal Information -->
        <Card>
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Personal Information</h3>
            <Button
              size="sm"
              variant="outline"
              @click="editPersonalInfo = !editPersonalInfo"
            >
              {{ editPersonalInfo ? 'Cancel' : 'Edit' }}
            </Button>
          </div>
          <div class="card-body">
            <form v-if="editPersonalInfo" @submit.prevent="updatePersonalInfo" class="space-y-4">
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Input
                  v-model="personalForm.first_name"
                  label="First Name"
                  :error="personalErrors.first_name"
                  required
                />
                <Input
                  v-model="personalForm.last_name"
                  label="Last Name"
                  :error="personalErrors.last_name"
                  required
                />
              </div>
              
              <Input
                v-model="personalForm.middle_name"
                label="Middle Name"
                :error="personalErrors.middle_name"
              />
              
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Input
                  v-model="personalForm.date_of_birth"
                  type="date"
                  label="Date of Birth"
                  :error="personalErrors.date_of_birth"
                />
                <Select
                  v-model="personalForm.gender"
                  label="Gender"
                  :options="genderOptions"
                  :error="personalErrors.gender"
                />
              </div>
              
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Input
                  v-model="personalForm.nationality"
                  label="Nationality"
                  :error="personalErrors.nationality"
                />
                <Input
                  v-model="personalForm.national_id"
                  label="National ID"
                  :error="personalErrors.national_id"
                />
              </div>
              
              <div class="flex justify-end space-x-3">
                <Button
                  type="button"
                  variant="secondary"
                  @click="editPersonalInfo = false"
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  variant="primary"
                  :loading="updatingPersonal"
                >
                  Save Changes
                </Button>
              </div>
            </form>
            
            <div v-else class="space-y-4">
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label class="text-sm font-medium text-gray-600">First Name</label>
                  <p class="text-gray-900">{{ user?.first_name || 'Not provided' }}</p>
                </div>
                <div>
                  <label class="text-sm font-medium text-gray-600">Last Name</label>
                  <p class="text-gray-900">{{ user?.last_name || 'Not provided' }}</p>
                </div>
              </div>
              
              <div v-if="user?.middle_name">
                <label class="text-sm font-medium text-gray-600">Middle Name</label>
                <p class="text-gray-900">{{ user.middle_name }}</p>
              </div>
              
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label class="text-sm font-medium text-gray-600">Date of Birth</label>
                  <p class="text-gray-900">{{ formatDate(user?.date_of_birth) || 'Not provided' }}</p>
                </div>
                <div>
                  <label class="text-sm font-medium text-gray-600">Gender</label>
                  <p class="text-gray-900">{{ user?.gender || 'Not provided' }}</p>
                </div>
              </div>
              
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label class="text-sm font-medium text-gray-600">Nationality</label>
                  <p class="text-gray-900">{{ user?.nationality || 'Not provided' }}</p>
                </div>
                <div>
                  <label class="text-sm font-medium text-gray-600">National ID</label>
                  <p class="text-gray-900">{{ user?.national_id || 'Not provided' }}</p>
                </div>
              </div>
            </div>
          </div>
        </Card>

        <!-- Contact Information -->
        <Card>
          <div class="card-header">
            <h3 class="text-lg font-semibold text-gray-900">Contact Information</h3>
            <Button
              size="sm"
              variant="outline"
              @click="editContactInfo = !editContactInfo"
            >
              {{ editContactInfo ? 'Cancel' : 'Edit' }}
            </Button>
          </div>
          <div class="card-body">
            <form v-if="editContactInfo" @submit.prevent="updateContactInfo" class="space-y-4">
              <Input
                v-model="contactForm.email"
                type="email"
                label="Email Address"
                :error="contactErrors.email"
                required
              />
              
              <Input
                v-model="contactForm.phone_number"
                type="tel"
                label="Phone Number"
                :error="contactErrors.phone_number"
              />
              
              <Input
                v-model="contactForm.address"
                label="Address"
                :error="contactErrors.address"
              />
              
              <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                <Input
                  v-model="contactForm.city"
                  label="City"
                  :error="contactErrors.city"
                />
                <Input
                  v-model="contactForm.state"
                  label="State/Region"
                  :error="contactErrors.state"
                />
                <Input
                  v-model="contactForm.country"
                  label="Country"
                  :error="contactErrors.country"
                />
              </div>
              
              <div class="flex justify-end space-x-3">
                <Button
                  type="button"
                  variant="secondary"
                  @click="editContactInfo = false"
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  variant="primary"
                  :loading="updatingContact"
                >
                  Save Changes
                </Button>
              </div>
            </form>
            
            <div v-else class="space-y-4">
              <div>
                <label class="text-sm font-medium text-gray-600">Email Address</label>
                <p class="text-gray-900">{{ user?.email || 'Not provided' }}</p>
              </div>
              
              <div>
                <label class="text-sm font-medium text-gray-600">Phone Number</label>
                <p class="text-gray-900">{{ user?.phone_number || 'Not provided' }}</p>
              </div>
              
              <div>
                <label class="text-sm font-medium text-gray-600">Address</label>
                <p class="text-gray-900">{{ user?.address || 'Not provided' }}</p>
              </div>
              
              <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <label class="text-sm font-medium text-gray-600">City</label>
                  <p class="text-gray-900">{{ user?.city || 'Not provided' }}</p>
                </div>
                <div>
                  <label class="text-sm font-medium text-gray-600">State/Region</label>
                  <p class="text-gray-900">{{ user?.state || 'Not provided' }}</p>
                </div>
                <div>
                  <label class="text-sm font-medium text-gray-600">Country</label>
                  <p class="text-gray-900">{{ user?.country || 'Not provided' }}</p>
                </div>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Security Settings -->
      <Card>
        <div class="card-header">
          <h3 class="text-lg font-semibold text-gray-900">Security Settings</h3>
        </div>
        <div class="card-body">
          <div class="space-y-6">
            <!-- Change Password -->
            <div class="border-b border-gray-200 pb-6">
              <h4 class="text-md font-medium text-gray-900 mb-4">Change Password</h4>
              <form @submit.prevent="changePassword" class="space-y-4">
                <Input
                  v-model="passwordForm.current_password"
                  type="password"
                  label="Current Password"
                  :error="passwordErrors.current_password"
                  required
                />
                
                <Input
                  v-model="passwordForm.new_password"
                  type="password"
                  label="New Password"
                  :error="passwordErrors.new_password"
                  required
                />
                
                <Input
                  v-model="passwordForm.confirm_password"
                  type="password"
                  label="Confirm New Password"
                  :error="passwordErrors.confirm_password"
                  required
                />
                
                <div class="flex justify-end">
                  <Button
                    type="submit"
                    variant="primary"
                    :loading="changingPassword"
                  >
                    Change Password
                  </Button>
                </div>
              </form>
            </div>

            <!-- Two-Factor Authentication -->
            <div class="border-b border-gray-200 pb-6">
              <div class="flex items-center justify-between">
                <div>
                  <h4 class="text-md font-medium text-gray-900">Two-Factor Authentication</h4>
                  <p class="text-sm text-gray-600">Add an extra layer of security to your account</p>
                </div>
                <Button variant="outline">
                  {{ twoFactorEnabled ? 'Disable' : 'Enable' }} 2FA
                </Button>
              </div>
            </div>

            <!-- Login Sessions -->
            <div class="border-b border-gray-200 pb-6">
              <h4 class="text-md font-medium text-gray-900 mb-4">Active Sessions</h4>
              <div class="space-y-3">
                <div
                  v-for="session in activeSessions"
                  :key="session.id"
                  class="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
                >
                  <div>
                    <p class="text-sm font-medium text-gray-900">{{ session.device }}</p>
                    <p class="text-xs text-gray-500">{{ session.location }} • {{ session.last_active }}</p>
                  </div>
                  <div class="flex items-center space-x-2">
                    <Badge v-if="session.current" variant="primary">Current</Badge>
                    <Button
                      v-if="!session.current"
                      size="sm"
                      variant="outline"
                      @click="revokeSession(session.id)"
                    >
                      Revoke
                    </Button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Sign Out -->
            <div>
              <h4 class="text-md font-medium text-gray-900 mb-4">Sign Out</h4>
              <p class="text-sm text-gray-600 mb-4">Sign out of your account on this device</p>
              <Button
                variant="outline"
                class="text-red-600 border-red-200 hover:bg-red-50 hover:border-red-300"
                @click="handleSignOut"
              >
                <ArrowRightOnRectangleIcon class="h-4 w-4 mr-2" />
                Sign Out
              </Button>
            </div>
          </div>
        </div>
      </Card>

      <!-- Avatar Upload Modal -->
      <Modal
        :is-open="showAvatarModal"
        title="Update Profile Picture"
        @close="showAvatarModal = false"
      >
        <div class="space-y-4">
          <div class="text-center">
            <div class="h-32 w-32 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <span class="text-4xl font-bold text-primary-700">
                {{ userInitials }}
              </span>
            </div>
            <p class="text-sm text-gray-600">Upload a new profile picture</p>
          </div>
          
          <FileUpload
            v-model="avatarForm.files"
            accept=".jpg,.jpeg,.png"
            accept-text="JPG, PNG up to 5MB"
            @upload="handleAvatarUpload"
          />
          
          <div class="flex justify-end space-x-3">
            <Button
              variant="secondary"
              @click="showAvatarModal = false"
            >
              Cancel
            </Button>
            <Button
              variant="primary"
              :loading="uploadingAvatar"
              @click="uploadAvatar"
            >
              Update Picture
            </Button>
          </div>
        </div>
      </Modal>
    </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useToast } from 'vue-toastification'
import { CameraIcon, ArrowRightOnRectangleIcon } from '@heroicons/vue/24/outline'

import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Badge from '@/components/ui/Badge.vue'
import Modal from '@/components/ui/Modal.vue'
import FileUpload from '@/components/ui/FileUpload.vue'
import { profileAPI } from '@/services/api'
import api from '@/services/api'

export default {
  name: 'Profile',
  components: {
    CameraIcon,
    ArrowRightOnRectangleIcon,
    Card,
    Button,
    Input,
    Select,
    Badge,
    Modal,
    FileUpload
  },
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    const toast = useToast()

    // State
    const editPersonalInfo = ref(false)
    const editContactInfo = ref(false)
    const showAvatarModal = ref(false)
    const updatingPersonal = ref(false)
    const updatingContact = ref(false)
    const changingPassword = ref(false)
    const uploadingAvatar = ref(false)
    const twoFactorEnabled = ref(false)

    // Forms
    const personalForm = reactive({
      first_name: '',
      last_name: '',
      middle_name: '',
      date_of_birth: '',
      gender: '',
      nationality: '',
      national_id: ''
    })

    const contactForm = reactive({
      email: '',
      phone_number: '',
      address: '',
      city: '',
      state: '',
      country: ''
    })

    const passwordForm = reactive({
      current_password: '',
      new_password: '',
      confirm_password: ''
    })

    const avatarForm = reactive({
      files: []
    })

    // Errors
    const personalErrors = reactive({})
    const contactErrors = reactive({})
    const passwordErrors = reactive({})

    // Options
    const genderOptions = [
      { value: 'male', label: 'Male' },
      { value: 'female', label: 'Female' },
      { value: 'other', label: 'Other' }
    ]

    // Data
    const activeSessions = ref([])
    const loadingSessions = ref(false)

    // Computed
    const user = computed(() => authStore.user)
    const userFullName = computed(() => authStore.userFullName)
    const activeAccount = computed(() => authStore.activeAccount)
    const userInitials = computed(() => {
      if (!authStore.user) return 'U'
      const { first_name, last_name } = authStore.user
      return `${first_name?.[0] || ''}${last_name?.[0] || ''}`.toUpperCase()
    })

    // Methods
    const loadUserData = () => {
      if (user.value) {
        // Load personal info
        personalForm.first_name = user.value.first_name || ''
        personalForm.last_name = user.value.last_name || ''
        personalForm.middle_name = user.value.middle_name || ''
        personalForm.date_of_birth = user.value.date_of_birth || ''
        personalForm.gender = user.value.gender || ''
        personalForm.nationality = user.value.nationality || ''
        personalForm.national_id = user.value.national_id || ''

        // Load contact info
        contactForm.email = user.value.email || ''
        contactForm.phone_number = user.value.phone_number || ''
        contactForm.address = user.value.address || ''
        contactForm.city = user.value.city || ''
        contactForm.state = user.value.state || ''
        contactForm.country = user.value.country || ''
      }
    }

    const updatePersonalInfo = async () => {
      updatingPersonal.value = true
      clearPersonalErrors()

      try {
        await profileAPI.updateProfile(personalForm)
        toast.success('Personal information updated successfully!')
        editPersonalInfo.value = false
        await authStore.fetchCurrentUser()
      } catch (error) {
        console.error('Failed to update personal info:', error)
        toast.error('Failed to update personal information')
      } finally {
        updatingPersonal.value = false
      }
    }

    const updateContactInfo = async () => {
      updatingContact.value = true
      clearContactErrors()

      try {
        await profileAPI.updateProfile(contactForm)
        toast.success('Contact information updated successfully!')
        editContactInfo.value = false
        await authStore.fetchCurrentUser()
      } catch (error) {
        console.error('Failed to update contact info:', error)
        toast.error('Failed to update contact information')
      } finally {
        updatingContact.value = false
      }
    }

    const changePassword = async () => {
      clearPasswordErrors()

      // Validate passwords match
      if (passwordForm.new_password !== passwordForm.confirm_password) {
        passwordErrors.confirm_password = 'Passwords do not match'
        return
      }

      changingPassword.value = true

      try {
        await profileAPI.updatePassword({
          current_password: passwordForm.current_password,
          new_password: passwordForm.new_password
        })
        toast.success('Password changed successfully!')
        
        // Reset form
        passwordForm.current_password = ''
        passwordForm.new_password = ''
        passwordForm.confirm_password = ''
      } catch (error) {
        console.error('Failed to change password:', error)
        toast.error('Failed to change password')
      } finally {
        changingPassword.value = false
      }
    }

    const handleAvatarUpload = async ({ file, formData, index }) => {
      try {
        await profileAPI.uploadAvatar(formData)
        toast.success('Profile picture updated successfully!')
        showAvatarModal.value = false
        await authStore.fetchCurrentUser()
      } catch (error) {
        console.error('Failed to upload avatar:', error)
        toast.error('Failed to update profile picture')
      }
    }

    const uploadAvatar = () => {
      if (avatarForm.files.length > 0) {
        const formData = new FormData()
        formData.append('avatar', avatarForm.files[0])
        handleAvatarUpload({ file: avatarForm.files[0], formData, index: 0 })
      }
    }

    const revokeSession = async (sessionId) => {
      if (confirm('Are you sure you want to revoke this session?')) {
        try {
          await api.post(`/user-sessions/${sessionId}/revoke/`)
          activeSessions.value = activeSessions.value.filter(s => s.id !== sessionId)
          toast.success('Session revoked successfully!')
        } catch (error) {
          console.error('Failed to revoke session:', error)
          toast.error('Failed to revoke session')
        }
      }
    }

    const fetchActiveSessions = async () => {
      try {
        loadingSessions.value = true
        const response = await api.get('/user-sessions/active_sessions/')
        activeSessions.value = response.data || []
      } catch (error) {
        console.error('Failed to fetch active sessions:', error)
        toast.error('Failed to load active sessions')
      } finally {
        loadingSessions.value = false
      }
    }

    const formatDate = (date) => {
      if (!date) return 'Not provided'
      return new Date(date).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    }

    const clearPersonalErrors = () => {
      Object.keys(personalErrors).forEach(key => delete personalErrors[key])
    }

    const clearContactErrors = () => {
      Object.keys(contactErrors).forEach(key => delete contactErrors[key])
    }

    const clearPasswordErrors = () => {
      Object.keys(passwordErrors).forEach(key => delete passwordErrors[key])
    }

    const handleSignOut = async () => {
      try {
        await authStore.logout()
        toast.success('Signed out successfully')
        router.push('/login')
      } catch (error) {
        console.error('Sign out error:', error)
        toast.error('Failed to sign out')
      }
    }

    onMounted(() => {
      loadUserData()
      fetchActiveSessions()
    })

    return {
      editPersonalInfo,
      editContactInfo,
      showAvatarModal,
      updatingPersonal,
      updatingContact,
      changingPassword,
      uploadingAvatar,
      twoFactorEnabled,
      personalForm,
      contactForm,
      passwordForm,
      avatarForm,
      personalErrors,
      contactErrors,
      passwordErrors,
      genderOptions,
      activeSessions,
      loadingSessions,
      user,
      userFullName,
      activeAccount,
      userInitials,
      updatePersonalInfo,
      updateContactInfo,
      changePassword,
      handleAvatarUpload,
      uploadAvatar,
      revokeSession,
      fetchActiveSessions,
      formatDate,
      handleSignOut
    }
  }
}
</script>
