<template>
  <div class="student-courses">
    <div class="page-header">
      <h1>My Courses</h1>
      <p>View your enrolled courses, schedules, and course materials</p>
    </div>
    
    <div class="courses-content">
      <el-empty description="Course management features coming soon">
        <el-button type="primary" @click="goBack">Go Back</el-button>
      </el-empty>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const goBack = () => {
  router.push('/portal')
}
</script>

<style scoped>
.student-courses {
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

.courses-content {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}
</style>
