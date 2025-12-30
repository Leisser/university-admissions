<template>
  <div class="student-grades">
    <div class="page-header">
      <h1>Grades & GPA</h1>
      <p>View your academic performance and grade history</p>
    </div>
    
    <div class="grades-content">
      <el-empty description="Grade tracking features coming soon">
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
.student-grades {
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

.grades-content {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}
</style>
