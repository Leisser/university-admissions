<template>
  <div class="login-page">
    <!-- Background Elements -->
    <div class="bg-animation">
      <div class="floating-shapes">
        <div class="shape shape-1"></div>
        <div class="shape shape-2"></div>
        <div class="shape shape-3"></div>
        <div class="shape shape-4"></div>
      </div>
    </div>
    
    <!-- Main Content -->
    <div class="login-container">
      <!-- Left Side - Branding -->
      <div class="brand-section">
        <div class="brand-content">
          <div class="university-logo">
            <div class="logo-icon">
              <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
                <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
                <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
              </svg>
            </div>
            <h1>Student Portal</h1>
            <p>Empowering students with seamless academic experiences</p>
          </div>
          
          <div class="features">
            <div class="feature-item">
              <div class="feature-icon">📚</div>
              <span>Academic Records</span>
            </div>
            <div class="feature-item">
              <div class="feature-icon">💰</div>
              <span>Financial Portal</span>
            </div>
            <div class="feature-item">
              <div class="feature-icon">📊</div>
              <span>Grade Tracking</span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Right Side - Login Form -->
      <div class="form-section">
        <div class="login-card">
          <div class="login-header">
            <h2>Welcome Back</h2>
            <p>Sign in to your student portal</p>
          </div>
          
          <el-form :model="loginForm" :rules="rules" ref="loginFormRef" class="login-form">
            <el-form-item prop="email">
              <div class="input-wrapper">
                <el-input
                  v-model="loginForm.email"
                  placeholder="Enter your student email"
                  size="large"
                  class="custom-input"
                >
                  <template #prefix>
                    <el-icon class="input-icon"><User /></el-icon>
                  </template>
                </el-input>
              </div>
            </el-form-item>
            
            <el-form-item prop="password">
              <div class="input-wrapper">
                <el-input
                  v-model="loginForm.password"
                  type="password"
                  placeholder="Enter your password"
                  size="large"
                  class="custom-input"
                  show-password
                >
                  <template #prefix>
                    <el-icon class="input-icon"><Lock /></el-icon>
                  </template>
                </el-input>
              </div>
            </el-form-item>
            
            <div class="form-options">
              <el-checkbox v-model="rememberMe" class="remember-checkbox">
                Remember me
              </el-checkbox>
              <a href="#" @click="forgotPassword = true" class="forgot-link">
                Forgot password?
              </a>
            </div>
            
            <el-form-item>
              <el-button
                type="primary"
                size="large"
                :loading="loading"
                @click="handleLogin"
                class="login-button"
              >
                <span v-if="!loading">Sign In</span>
                <span v-else>Signing In...</span>
              </el-button>
            </el-form-item>
          </el-form>
          
          <div class="login-footer">
            <div class="divider">
              <span>or</span>
            </div>
            <p class="signup-text">
              New to our university? 
              <a href="#" @click="showSignup = true" class="signup-link">
                Create an account
              </a>
            </p>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Signup Modal -->
    <el-dialog v-model="showSignup" title="Student Registration" width="500px">
      <el-form :model="signupForm" :rules="signupRules" ref="signupFormRef">
        <el-form-item prop="studentId">
          <el-input v-model="signupForm.studentId" placeholder="Student ID" />
        </el-form-item>
        <el-form-item prop="name">
          <el-input v-model="signupForm.name" placeholder="Full Name" />
        </el-form-item>
        <el-form-item prop="email">
          <el-input v-model="signupForm.email" placeholder="Email" />
        </el-form-item>
        <el-form-item prop="phone">
          <el-input v-model="signupForm.phone" placeholder="Phone Number" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input v-model="signupForm.password" type="password" placeholder="Password" />
        </el-form-item>
        <el-form-item prop="confirmPassword">
          <el-input v-model="signupForm.confirmPassword" type="password" placeholder="Confirm Password" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showSignup = false">Cancel</el-button>
        <el-button type="primary" @click="handleSignup">Register</el-button>
      </template>
    </el-dialog>
    
    <!-- Forgot Password Modal -->
    <el-dialog v-model="forgotPassword" title="Reset Password" width="400px">
      <el-form :model="resetForm" ref="resetFormRef">
        <el-form-item>
          <el-input v-model="resetForm.email" placeholder="Enter your email" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="forgotPassword = false">Cancel</el-button>
        <el-button type="primary" @click="handleResetPassword">Send Reset Link</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(false)
const showSignup = ref(false)
const forgotPassword = ref(false)
const rememberMe = ref(false)
const loginFormRef = ref()
const signupFormRef = ref()
const resetFormRef = ref()

const loginForm = reactive({
  email: '',
  password: ''
})

const signupForm = reactive({
  studentId: '',
  name: '',
  email: '',
  phone: '',
  password: '',
  confirmPassword: ''
})

const resetForm = reactive({
  email: ''
})

const rules = {
  email: [
    { required: true, message: 'Please enter your email', trigger: 'blur' },
    { type: 'email', message: 'Please enter a valid email', trigger: 'blur' }
  ],
  password: [
    { required: true, message: 'Please enter your password', trigger: 'blur' },
    { min: 6, message: 'Password must be at least 6 characters', trigger: 'blur' }
  ]
}

const signupRules = {
  studentId: [
    { required: true, message: 'Please enter your student ID', trigger: 'blur' }
  ],
  name: [
    { required: true, message: 'Please enter your name', trigger: 'blur' }
  ],
  email: [
    { required: true, message: 'Please enter your email', trigger: 'blur' },
    { type: 'email', message: 'Please enter a valid email', trigger: 'blur' }
  ],
  phone: [
    { required: true, message: 'Please enter your phone number', trigger: 'blur' }
  ],
  password: [
    { required: true, message: 'Please enter your password', trigger: 'blur' },
    { min: 6, message: 'Password must be at least 6 characters', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: 'Please confirm your password', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== signupForm.password) {
          callback(new Error('Passwords do not match'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const handleLogin = async () => {
  if (!loginFormRef.value) return
  
  await loginFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        // For development, simulate successful login
        await new Promise(resolve => setTimeout(resolve, 1000))
        
        // Mock authentication
        authStore.setUser({
          id: 1,
          email: loginForm.email,
          name: 'Student User',
          role: 'student',
          studentId: 'STU001'
        })
        
        ElMessage.success('Login successful!')
        router.push('/portal')
      } catch (error) {
        ElMessage.error('Login failed. Please try again.')
      } finally {
        loading.value = false
      }
    }
  })
}

const handleSignup = async () => {
  if (!signupFormRef.value) return
  
  await signupFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        // For development, simulate successful signup
        await new Promise(resolve => setTimeout(resolve, 1000))
        
        ElMessage.success('Registration successful!')
        showSignup.value = false
        
        // Auto-fill login form
        loginForm.email = signupForm.email
      } catch (error) {
        ElMessage.error('Registration failed. Please try again.')
      }
    }
  })
}

const handleResetPassword = async () => {
  try {
    await new Promise(resolve => setTimeout(resolve, 1000))
    ElMessage.success('Password reset link sent to your email!')
    forgotPassword.value = false
  } catch (error) {
    ElMessage.error('Failed to send reset link. Please try again.')
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  overflow: hidden;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 25%, #0f3460 50%, #533483 75%, #7209b7 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  z-index: 9999;
}

.login-container {
  display: flex;
  width: 100%;
  max-width: 1200px;
  min-height: 600px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 24px;
  box-shadow: 0 25px 50px rgba(0, 0, 0, 0.25);
  backdrop-filter: blur(20px);
  overflow: hidden;
  position: relative;
  z-index: 2;
}

/* Background Animation */
.bg-animation {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  z-index: 1;
}

.floating-shapes {
  position: relative;
  width: 100%;
  height: 100%;
}

.shape {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  animation: float 6s ease-in-out infinite;
}

.shape-1 {
  width: 80px;
  height: 80px;
  top: 20%;
  left: 10%;
  animation-delay: 0s;
}

.shape-2 {
  width: 120px;
  height: 120px;
  top: 60%;
  right: 15%;
  animation-delay: 2s;
}

.shape-3 {
  width: 60px;
  height: 60px;
  top: 80%;
  left: 20%;
  animation-delay: 4s;
}

.shape-4 {
  width: 100px;
  height: 100px;
  top: 10%;
  right: 30%;
  animation-delay: 1s;
}

@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(180deg); }
}


/* Brand Section */
.brand-section {
  flex: 1;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
  padding: 60px 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

.brand-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="rgba(255,255,255,0.1)"/><circle cx="75" cy="75" r="1" fill="rgba(255,255,255,0.1)"/><circle cx="50" cy="10" r="0.5" fill="rgba(255,255,255,0.05)"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>');
  opacity: 0.3;
}

.brand-content {
  text-align: center;
  color: white;
  position: relative;
  z-index: 1;
}

.university-logo {
  margin-bottom: 40px;
}

.logo-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 20px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.3);
}

.logo-icon svg {
  width: 40px;
  height: 40px;
  color: white;
}

.university-logo h1 {
  font-size: 32px;
  font-weight: 700;
  margin: 0 0 10px 0;
  letter-spacing: -0.5px;
}

.university-logo p {
  font-size: 16px;
  opacity: 0.9;
  margin: 0;
  font-weight: 300;
}

.features {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px 20px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  transition: all 0.3s ease;
}

.feature-item:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateX(5px);
}

.feature-icon {
  font-size: 24px;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 10px;
}

.feature-item span {
  font-weight: 500;
  font-size: 16px;
}

/* Form Section */
.form-section {
  flex: 1;
  padding: 60px 40px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-card {
  width: 100%;
  max-width: 400px;
}

.login-header {
  text-align: center;
  margin-bottom: 40px;
}

.login-header h2 {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0 0 8px 0;
  letter-spacing: -0.5px;
}

.login-header p {
  font-size: 16px;
  color: #6B7280;
  margin: 0;
  font-weight: 400;
}

.login-form {
  margin-bottom: 30px;
}

.input-wrapper {
  margin-bottom: 20px;
}

.custom-input {
  height: 56px;
}

.custom-input :deep(.el-input__wrapper) {
  border-radius: 12px;
  border: 2px solid #E5E7EB;
  box-shadow: none;
  transition: all 0.3s ease;
  background: #FAFAFA;
}

.custom-input :deep(.el-input__wrapper:hover) {
  border-color: #1a1a2e;
}

.custom-input :deep(.el-input__wrapper.is-focus) {
  border-color: #1a1a2e;
  box-shadow: 0 0 0 3px rgba(26, 26, 46, 0.1);
  background: white;
}

.input-icon {
  color: #1a1a2e;
  font-size: 18px;
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.remember-checkbox :deep(.el-checkbox__label) {
  color: #6B7280;
  font-size: 14px;
}

.forgot-link {
  color: #1a1a2e;
  text-decoration: none;
  font-size: 14px;
  font-weight: 500;
  transition: color 0.3s ease;
}

.forgot-link:hover {
  color: #533483;
  text-decoration: underline;
}

.login-button {
  width: 100%;
  height: 56px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 12px;
  background: linear-gradient(135deg, #1a1a2e 0%, #533483 100%);
  border: none;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.login-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px rgba(26, 26, 46, 0.3);
}

.login-button:active {
  transform: translateY(0);
}

.login-footer {
  text-align: center;
}

.divider {
  position: relative;
  margin: 30px 0;
  text-align: center;
}

.divider::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 0;
  right: 0;
  height: 1px;
  background: #E5E7EB;
}

.divider span {
  background: white;
  padding: 0 20px;
  color: #6B7280;
  font-size: 14px;
  position: relative;
}

.signup-text {
  color: #6B7280;
  font-size: 14px;
  margin: 0;
}

.signup-link {
  color: #1a1a2e;
  text-decoration: none;
  font-weight: 600;
  transition: color 0.3s ease;
}

.signup-link:hover {
  color: #533483;
  text-decoration: underline;
}

/* Responsive Design */
@media (max-width: 768px) {
  .login-container {
    flex-direction: column;
    margin: 20px;
    min-height: auto;
  }
  
  .brand-section {
    padding: 40px 20px;
  }
  
  .form-section {
    padding: 40px 20px;
  }
  
  .features {
    flex-direction: row;
    flex-wrap: wrap;
    gap: 10px;
  }
  
  .feature-item {
    flex: 1;
    min-width: 120px;
  }
}

/* Loading Animation */
.login-button.is-loading {
  pointer-events: none;
}

.login-button.is-loading::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 20px;
  height: 20px;
  margin: -10px 0 0 -10px;
  border: 2px solid transparent;
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}
</style>
