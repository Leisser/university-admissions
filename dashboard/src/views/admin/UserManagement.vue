<template>
  <div class="user-management">
    <div class="page-header">
      <h1>User Management</h1>
      <p>Manage system users, roles, and permissions</p>
    </div>
    
    <div class="management-content">
      <div class="filters-section">
        <el-input
          v-model="searchQuery"
          placeholder="Search users..."
          clearable
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        
        <el-button type="primary" @click="addUser">
          <el-icon><Plus /></el-icon>
          Add User
        </el-button>
      </div>
      
      <el-table :data="users" style="width: 100%">
        <el-table-column prop="name" label="Name" />
        <el-table-column prop="email" label="Email" />
        <el-table-column prop="role" label="Role" />
        <el-table-column prop="status" label="Status">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'active' ? 'success' : 'danger'">
              {{ scope.row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Actions">
          <template #default="scope">
            <el-button size="small" @click="editUser(scope.row)">Edit</el-button>
            <el-button size="small" type="danger" @click="deleteUser(scope.row)">Delete</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'

const searchQuery = ref('')
const users = ref([
  { id: 1, name: 'John Doe', email: 'john@example.com', role: 'Admin', status: 'active' },
  { id: 2, name: 'Jane Smith', email: 'jane@example.com', role: 'Staff', status: 'active' }
])

const addUser = () => {
  ElMessage.info('Add user feature coming soon')
}

const editUser = (user) => {
  ElMessage.info(`Editing user ${user.name}`)
}

const deleteUser = (user) => {
  ElMessage.info(`Deleting user ${user.name}`)
}
</script>

<style scoped>
.user-management {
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

.management-content {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.filters-section {
  display: flex;
  gap: 20px;
  margin-bottom: 30px;
  align-items: center;
}

.filters-section .el-input {
  flex: 1;
}
</style>
