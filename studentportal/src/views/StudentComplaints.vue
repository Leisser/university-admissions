<template>
  <div class="student-complaints">
    <!-- Page Header -->
    <div class="page-header">
      <h1>Complaints</h1>
      <p>File a complaint or view the status of your reported issues</p>
    </div>

    <!-- Tabs -->
    <el-tabs v-model="activeTab" class="complaints-tabs">
      <!-- My Complaints Tab -->
      <el-tab-pane label="My Complaints" name="list">
        <div class="complaints-list-section">
          <div class="section-header">
            <h3>My Reported Issues</h3>
            <el-button type="primary" @click="activeTab = 'file'">
              File New Complaint
            </el-button>
          </div>

          <el-table :data="complaints" style="width: 100%" v-loading="loading">
            <el-table-column prop="created_at" label="Date" width="120">
              <template #default="scope">
                {{ formatDate(scope.row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column prop="title" label="Title" />
            <el-table-column prop="category" label="Category" width="150">
              <template #default="scope">
                <el-tag size="small">{{ formatCategory(scope.row.category) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="Status" width="120">
              <template #default="scope">
                <el-tag :type="getStatusType(scope.row.status)" size="small">
                  {{ scope.row.status_display }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="Actions" width="120">
              <template #default="scope">
                <el-button size="small" @click="viewComplaint(scope.row)">
                  View
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>

      <!-- File Complaint Tab -->
      <el-tab-pane label="File Complaint" name="file">
        <div class="file-complaint-section">
          <div class="form-card">
            <h3>File a New Complaint</h3>
            <el-form :model="form" :rules="rules" ref="complaintForm" label-width="120px">
              
              <el-form-item label="Title" prop="title">
                <el-input v-model="form.title" placeholder="Brief title of your complaint" />
              </el-form-item>

              <el-form-item label="Category" prop="category">
                <el-select v-model="form.category" placeholder="Select category" @change="handleCategoryChange">
                  <el-option label="User (Student/Staff)" value="user" />
                  <el-option label="University" value="university" />
                  <el-option label="Branch (School/College)" value="branch" />
                  <el-option label="Faculty Member" value="faculty" />
                </el-select>
              </el-form-item>

              <!-- Dynamic Target Fields -->
              <el-form-item v-if="form.category === 'user'" label="Target User" prop="target_user">
                <el-select v-model="form.target_user" placeholder="Select user" filterable remote :remote-method="searchUsers" :loading="searchLoading">
                  <el-option v-for="item in userOptions" :key="item.id" :label="item.name" :value="item.id" />
                </el-select>
              </el-form-item>

              <el-form-item v-if="form.category === 'university'" label="University" prop="target_university">
                <el-select v-model="form.target_university" placeholder="Select university">
                  <el-option v-for="item in universityOptions" :key="item.id" :label="item.name" :value="item.id" />
                </el-select>
              </el-form-item>

              <el-form-item v-if="form.category === 'branch'" label="School/Branch" prop="target_school">
                <el-select v-model="form.target_school" placeholder="Select school">
                  <el-option v-for="item in schoolOptions" :key="item.id" :label="item.name" :value="item.id" />
                </el-select>
              </el-form-item>

              <el-form-item v-if="form.category === 'faculty'" label="Faculty Member" prop="target_faculty">
                <el-select v-model="form.target_faculty" placeholder="Select faculty" filterable>
                  <el-option v-for="item in facultyOptions" :key="item.id" :label="item.name" :value="item.id" />
                </el-select>
              </el-form-item>

              <el-form-item label="Description" prop="description">
                <el-input v-model="form.description" type="textarea" :rows="4" placeholder="Detailed description of the issue" />
              </el-form-item>

              <el-form-item label="Evidence">
                <el-upload
                  class="upload-demo"
                  action="#"
                  :auto-upload="false"
                  :on-change="handleFileChange"
                  :limit="1"
                >
                  <el-button type="primary">Select File</el-button>
                  <template #tip>
                    <div class="el-upload__tip">
                      Optional: Upload supporting documents or images
                    </div>
                  </template>
                </el-upload>
              </el-form-item>

              <el-form-item>
                <el-button type="primary" @click="submitComplaint" :loading="submitting">Submit Complaint</el-button>
                <el-button @click="resetForm">Reset</el-button>
              </el-form-item>
            </el-form>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- View Complaint Dialog -->
    <el-dialog v-model="dialogVisible" title="Complaint Details" width="50%">
      <div v-if="selectedComplaint" class="complaint-details">
        <h4>{{ selectedComplaint.title }}</h4>
        <div class="detail-row">
          <span class="label">Status:</span>
          <el-tag :type="getStatusType(selectedComplaint.status)">{{ selectedComplaint.status_display }}</el-tag>
        </div>
        <div class="detail-row">
          <span class="label">Category:</span>
          <span>{{ formatCategory(selectedComplaint.category) }}</span>
        </div>
        <div class="detail-row">
          <span class="label">Date Filed:</span>
          <span>{{ formatDate(selectedComplaint.created_at) }}</span>
        </div>
        <div class="description-box">
          <h5>Description</h5>
          <p>{{ selectedComplaint.description }}</p>
        </div>
        <div v-if="selectedComplaint.evidence" class="evidence-box">
            <h5>Evidence</h5>
            <a :href="selectedComplaint.evidence" target="_blank">View Evidence</a>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

// State
const activeTab = ref('list')
const loading = ref(false)
const submitting = ref(false)
const complaints = ref([])
const dialogVisible = ref(false)
const selectedComplaint = ref(null)
const searchLoading = ref(false)

// Form State
const complaintForm = ref(null)
const form = reactive({
  title: '',
  category: '',
  target_user: null,
  target_university: null,
  target_school: null,
  target_faculty: null,
  description: '',
  evidence: null
})

// Options for selects (Mock data for now, should fetch from API)
const userOptions = ref([])
const universityOptions = ref([])
const schoolOptions = ref([])
const facultyOptions = ref([])

const rules = {
  title: [{ required: true, message: 'Please enter a title', trigger: 'blur' }],
  category: [{ required: true, message: 'Please select a category', trigger: 'change' }],
  description: [{ required: true, message: 'Please enter a description', trigger: 'blur' }],
  target_user: [{ required: true, message: 'Please select a user', trigger: 'change' }],
  target_university: [{ required: true, message: 'Please select a university', trigger: 'change' }],
  target_school: [{ required: true, message: 'Please select a school', trigger: 'change' }],
  target_faculty: [{ required: true, message: 'Please select a faculty member', trigger: 'change' }]
}

// Methods
const fetchComplaints = async () => {
  loading.value = true
  try {
    // Replace with actual API call
    // const response = await axios.get('/api/complaints/')
    // complaints.value = response.data
    
    // Mock Data
    setTimeout(() => {
        complaints.value = [
            {
                id: 1,
                title: 'Library Noise',
                category: 'university',
                status: 'pending',
                status_display: 'Pending',
                created_at: '2023-10-25T10:00:00Z',
                description: 'The library is too noisy.',
                evidence: null
            },
            {
                id: 2,
                title: 'Grade Dispute',
                category: 'faculty',
                status: 'in_progress',
                status_display: 'In Progress',
                created_at: '2023-10-20T14:30:00Z',
                description: 'I believe my grade for CS101 was incorrect.',
                evidence: null
            }
        ]
        loading.value = false
    }, 500)
    
  } catch (error) {
    console.error('Error fetching complaints:', error)
    ElMessage.error('Failed to load complaints')
    loading.value = false
  }
}

const fetchOptions = async () => {
    // Mock fetching options
    universityOptions.value = [{ id: '1', name: 'Test University' }] // Should fetch real ID
    schoolOptions.value = [{ id: '1', name: 'School of Engineering' }]
    facultyOptions.value = [{ id: '1', name: 'Dr. Faculty' }]
}

const searchUsers = (query) => {
    if (query) {
        searchLoading.value = true
        setTimeout(() => {
            userOptions.value = [{ id: '1', name: 'John Doe' }]
            searchLoading.value = false
        }, 200)
    } else {
        userOptions.value = []
    }
}

const handleCategoryChange = () => {
    // Reset target fields when category changes
    form.target_user = null
    form.target_university = null
    form.target_school = null
    form.target_faculty = null
}

const handleFileChange = (file) => {
  form.evidence = file.raw
}

const submitComplaint = async () => {
  if (!complaintForm.value) return
  
  await complaintForm.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        // Construct FormData for file upload
        const formData = new FormData()
        formData.append('title', form.title)
        formData.append('category', form.category)
        formData.append('description', form.description)
        
        if (form.category === 'user') formData.append('target_user', form.target_user)
        if (form.category === 'university') formData.append('target_university', form.target_university)
        if (form.category === 'branch') formData.append('target_school', form.target_school)
        if (form.category === 'faculty') formData.append('target_faculty', form.target_faculty)
        
        if (form.evidence) {
            formData.append('evidence', form.evidence)
        }

        // Replace with actual API call
        // await axios.post('/api/complaints/', formData, {
        //     headers: { 'Content-Type': 'multipart/form-data' }
        // })
        
        // Mock success
        await new Promise(resolve => setTimeout(resolve, 1000))

        ElMessage.success('Complaint submitted successfully')
        resetForm()
        activeTab.value = 'list'
        fetchComplaints()
      } catch (error) {
        console.error('Error submitting complaint:', error)
        ElMessage.error('Failed to submit complaint')
      } finally {
        submitting.value = false
      }
    }
  })
}

const resetForm = () => {
  if (complaintForm.value) {
    complaintForm.value.resetFields()
  }
  form.evidence = null
}

const viewComplaint = (complaint) => {
  selectedComplaint.value = complaint
  dialogVisible.value = true
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString()
}

const formatCategory = (category) => {
  const map = {
    'user': 'User',
    'university': 'University',
    'branch': 'Branch/School',
    'faculty': 'Faculty'
  }
  return map[category] || category
}

const getStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'in_progress': 'primary',
    'resolved': 'success',
    'dismissed': 'info'
  }
  return map[status] || 'info'
}

onMounted(() => {
  fetchComplaints()
  fetchOptions()
})
</script>

<style scoped>
.student-complaints {
  padding: 20px;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-header h1 {
  color: #2c3e50;
  font-size: 2.5rem;
  font-weight: 700;
  margin: 0 0 10px 0;
}

.page-header p {
  color: #666;
  font-size: 1.1rem;
  margin: 0;
}

.complaints-tabs {
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h3 {
  margin: 0;
  color: #2c3e50;
}

.form-card {
  max-width: 800px;
  margin: 0 auto;
}

.complaint-details {
  padding: 10px;
}

.detail-row {
  margin-bottom: 15px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.detail-row .label {
  font-weight: 600;
  color: #666;
  min-width: 100px;
}

.description-box {
  margin-top: 20px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
}

.description-box h5 {
  margin: 0 0 10px 0;
  color: #2c3e50;
}

.description-box p {
  margin: 0;
  color: #666;
  line-height: 1.5;
}

.evidence-box {
    margin-top: 15px;
}
</style>
