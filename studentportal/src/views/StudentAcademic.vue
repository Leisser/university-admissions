<template>
  <div class="student-academic">
    <!-- Page Header -->
    <div class="page-header">
      <h1>Academic Records</h1>
      <p>View your academic progress, transcripts, and academic information</p>
    </div>

    <!-- Academic Summary -->
    <div class="academic-summary">
      <div class="summary-card" v-for="summary in academicSummary" :key="summary.title">
        <div class="summary-icon" :class="summary.color">
          <el-icon size="24">
            <component :is="summary.icon" />
          </el-icon>
        </div>
        <div class="summary-content">
          <div class="summary-value">{{ summary.value }}</div>
          <div class="summary-title">{{ summary.title }}</div>
          <div class="summary-subtitle">{{ summary.subtitle }}</div>
        </div>
      </div>
    </div>

    <!-- Academic Information -->
    <div class="academic-info-section">
      <div class="info-card">
        <h3>Academic Information</h3>
        <div class="info-grid">
          <div class="info-item">
            <label>Program:</label>
            <span>{{ academicInfo.program }}</span>
          </div>
          <div class="info-item">
            <label>Current Year:</label>
            <span>{{ academicInfo.current_year }}</span>
          </div>
          <div class="info-item">
            <label>Current Semester:</label>
            <span>{{ academicInfo.current_semester }}</span>
          </div>
          <div class="info-item">
            <label>Expected Graduation:</label>
            <span>{{ academicInfo.expected_graduation }}</span>
          </div>
          <div class="info-item">
            <label>Academic Standing:</label>
            <el-tag :type="getStandingType(academicInfo.standing)" size="large">
              {{ academicInfo.standing }}
            </el-tag>
          </div>
          <div class="info-item">
            <label>Advisor:</label>
            <span>{{ academicInfo.advisor }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Current Courses -->
    <div class="courses-section">
      <div class="section-header">
        <h3>Current Semester Courses</h3>
        <el-button type="primary" size="small" @click="viewAllCourses">
          View All
        </el-button>
      </div>
      
      <div class="courses-grid">
        <div class="course-card" v-for="course in currentCourses" :key="course.id">
          <div class="course-header">
            <h4>{{ course.code }} - {{ course.name }}</h4>
            <el-tag :type="getCourseStatusType(course.status)" size="small">
              {{ course.status }}
            </el-tag>
          </div>
          <div class="course-info">
            <p><strong>Instructor:</strong> {{ course.instructor }}</p>
            <p><strong>Credits:</strong> {{ course.credits }}</p>
            <p><strong>Schedule:</strong> {{ course.schedule }}</p>
            <p><strong>Room:</strong> {{ course.room }}</p>
          </div>
          <div class="course-actions">
            <el-button size="small" @click="viewCourseDetails(course)">
              View Details
            </el-button>
            <el-button size="small" type="primary" @click="viewCourseMaterials(course)">
              Materials
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- Academic Progress -->
    <div class="progress-section">
      <h3>Academic Progress</h3>
      <div class="progress-grid">
        <div class="progress-card">
          <h4>Credits Progress</h4>
          <div class="progress-bar">
            <el-progress 
              :percentage="creditsProgress.percentage" 
              :color="creditsProgress.color"
              :stroke-width="20"
            />
          </div>
          <div class="progress-text">
            {{ creditsProgress.earned }} / {{ creditsProgress.required }} credits
          </div>
        </div>
        
        <div class="progress-card">
          <h4>GPA Trend</h4>
          <div class="gpa-chart">
            <canvas ref="gpaChart"></canvas>
          </div>
        </div>
      </div>
    </div>

    <!-- Grade History -->
    <div class="grades-section">
      <div class="section-header">
        <h3>Grade History</h3>
        <el-button type="primary" size="small" @click="downloadTranscript">
          Download Transcript
        </el-button>
      </div>
      
      <el-table :data="gradeHistory" style="width: 100%">
        <el-table-column prop="semester" label="Semester" width="120" />
        <el-table-column prop="course_code" label="Course" width="100" />
        <el-table-column prop="course_name" label="Course Name" />
        <el-table-column prop="credits" label="Credits" width="80" />
        <el-table-column prop="grade" label="Grade" width="80">
          <template #default="scope">
            <el-tag :type="getGradeType(scope.row.grade)" size="small">
              {{ scope.row.grade }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="gpa_points" label="GPA Points" width="100" />
        <el-table-column prop="semester_gpa" label="Semester GPA" width="120" />
      </el-table>
    </div>

    <!-- Academic Calendar -->
    <div class="calendar-section">
      <h3>Academic Calendar</h3>
      <div class="calendar-events">
        <div class="event-card" v-for="event in academicEvents" :key="event.id">
          <div class="event-date">
            <div class="event-day">{{ event.day }}</div>
            <div class="event-month">{{ event.month }}</div>
          </div>
          <div class="event-content">
            <h4>{{ event.title }}</h4>
            <p>{{ event.description }}</p>
            <div class="event-time">{{ event.time }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Trophy, Document, Calendar, User, ArrowUp, Clock
} from '@element-plus/icons-vue'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
)

// State
const gpaChart = ref(null)

const academicSummary = ref([
  {
    title: 'Current GPA',
    value: '3.75',
    subtitle: 'Out of 4.0',
    icon: Trophy,
    color: 'success'
  },
  {
    title: 'Credits Earned',
    value: '96',
    subtitle: 'Out of 120 required',
    icon: Document,
    color: 'primary'
  },
  {
    title: 'Current Semester',
    value: 'Semester 2',
    subtitle: 'Year 3',
    icon: Calendar,
    color: 'info'
  },
  {
    title: 'Academic Standing',
    value: 'Good',
    subtitle: 'In good standing',
    icon: User,
    color: 'success'
  }
])

const academicInfo = ref({
  program: 'Bachelor of Computer Science',
  current_year: 'Year 3',
  current_semester: 'Semester 2',
  expected_graduation: 'May 2025',
  standing: 'Good',
  advisor: 'Dr. Sarah Johnson'
})

const currentCourses = ref([
  {
    id: 1,
    code: 'CS301',
    name: 'Data Structures and Algorithms',
    instructor: 'Dr. Michael Brown',
    credits: 3,
    schedule: 'Mon, Wed, Fri 10:00 AM',
    room: 'CS Lab 101',
    status: 'active'
  },
  {
    id: 2,
    code: 'CS302',
    name: 'Database Systems',
    instructor: 'Dr. Emily Davis',
    credits: 3,
    schedule: 'Tue, Thu 2:00 PM',
    room: 'CS Lab 102',
    status: 'active'
  },
  {
    id: 3,
    code: 'CS303',
    name: 'Software Engineering',
    instructor: 'Dr. Robert Wilson',
    credits: 3,
    schedule: 'Mon, Wed 4:00 PM',
    room: 'CS Lab 103',
    status: 'active'
  },
  {
    id: 4,
    code: 'MATH301',
    name: 'Discrete Mathematics',
    instructor: 'Dr. Lisa Anderson',
    credits: 3,
    schedule: 'Tue, Thu 10:00 AM',
    room: 'Math 201',
    status: 'active'
  },
  {
    id: 5,
    code: 'ENG301',
    name: 'Technical Writing',
    instructor: 'Dr. James Taylor',
    credits: 2,
    schedule: 'Fri 2:00 PM',
    room: 'Eng 101',
    status: 'active'
  }
])

const creditsProgress = ref({
  earned: 96,
  required: 120,
  percentage: 80,
  color: '#8B0000'
})

const gradeHistory = ref([
  {
    semester: '2023/2024 S1',
    course_code: 'CS201',
    course_name: 'Programming Fundamentals',
    credits: 3,
    grade: 'A',
    gpa_points: 12.0,
    semester_gpa: 3.8
  },
  {
    semester: '2023/2024 S1',
    course_code: 'CS202',
    course_name: 'Computer Organization',
    credits: 3,
    grade: 'B+',
    gpa_points: 10.5,
    semester_gpa: 3.8
  },
  {
    semester: '2023/2024 S1',
    course_code: 'MATH201',
    course_name: 'Calculus II',
    credits: 3,
    grade: 'A-',
    gpa_points: 11.1,
    semester_gpa: 3.8
  },
  {
    semester: '2023/2024 S2',
    course_code: 'CS203',
    course_name: 'Data Structures',
    credits: 3,
    grade: 'A',
    gpa_points: 12.0,
    semester_gpa: 3.7
  },
  {
    semester: '2023/2024 S2',
    course_code: 'CS204',
    course_name: 'Computer Networks',
    credits: 3,
    grade: 'B+',
    gpa_points: 10.5,
    semester_gpa: 3.7
  }
])

const academicEvents = ref([
  {
    id: 1,
    day: '15',
    month: 'Feb',
    title: 'Midterm Exams Begin',
    description: 'Midterm examination period starts',
    time: 'All Day'
  },
  {
    id: 2,
    day: '22',
    month: 'Feb',
    title: 'Midterm Exams End',
    description: 'Midterm examination period ends',
    time: '5:00 PM'
  },
  {
    id: 3,
    day: '28',
    month: 'Feb',
    title: 'Course Registration Opens',
    description: 'Registration for next semester begins',
    time: '9:00 AM'
  },
  {
    id: 4,
    day: '15',
    month: 'Mar',
    title: 'Spring Break Begins',
    description: 'Spring break period starts',
    time: 'All Day'
  }
])

// Methods
const getStandingType = (standing) => {
  const types = {
    'Good': 'success',
    'Warning': 'warning',
    'Probation': 'danger',
    'Excellent': 'success'
  }
  return types[standing] || 'info'
}

const getCourseStatusType = (status) => {
  const types = {
    'active': 'success',
    'completed': 'primary',
    'dropped': 'danger',
    'incomplete': 'warning'
  }
  return types[status] || 'info'
}

const getGradeType = (grade) => {
  const types = {
    'A': 'success',
    'A-': 'success',
    'B+': 'primary',
    'B': 'primary',
    'B-': 'warning',
    'C+': 'warning',
    'C': 'warning',
    'C-': 'danger',
    'D': 'danger',
    'F': 'danger'
  }
  return types[grade] || 'info'
}

const viewAllCourses = () => {
  ElMessage.info('View all courses feature coming soon')
}

const viewCourseDetails = (course) => {
  ElMessage.info(`Viewing details for ${course.code}`)
}

const viewCourseMaterials = (course) => {
  ElMessage.info(`Viewing materials for ${course.code}`)
}

const downloadTranscript = () => {
  ElMessage.success('Downloading official transcript...')
}

const initGPAChart = async () => {
  await nextTick()
  
  if (gpaChart.value) {
    const ctx = gpaChart.value.getContext('2d')
    new ChartJS(ctx, {
      type: 'line',
      data: {
        labels: ['Year 1 S1', 'Year 1 S2', 'Year 2 S1', 'Year 2 S2', 'Year 3 S1', 'Year 3 S2'],
        datasets: [{
          label: 'GPA',
          data: [3.2, 3.4, 3.6, 3.5, 3.7, 3.75],
          borderColor: '#8B0000',
          backgroundColor: 'rgba(139, 0, 0, 0.1)',
          tension: 0.4,
          fill: true
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: false
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            max: 4.0,
            ticks: {
              stepSize: 0.5
            }
          }
        }
      }
    })
  }
}

onMounted(() => {
  initGPAChart()
})
</script>

<style scoped>
.student-academic {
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

.academic-summary {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.summary-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 15px;
  transition: transform 0.3s ease;
}

.summary-card:hover {
  transform: translateY(-5px);
}

.summary-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.summary-icon.primary {
  background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%);
}

.summary-icon.success {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
}

.summary-icon.info {
  background: linear-gradient(135deg, #17a2b8 0%, #6f42c1 100%);
}

.summary-value {
  font-size: 1.8rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 5px;
}

.summary-title {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 5px;
}

.summary-subtitle {
  color: #999;
  font-size: 0.8rem;
}

.academic-info-section {
  margin-bottom: 40px;
}

.info-card {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.info-card h3 {
  color: #2c3e50;
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0 0 20px 0;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.info-item label {
  font-weight: 600;
  color: #2c3e50;
  font-size: 0.9rem;
}

.info-item span {
  color: #666;
}

.courses-section,
.progress-section,
.grades-section,
.calendar-section {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  margin-bottom: 30px;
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
  font-size: 1.2rem;
  font-weight: 600;
}

.courses-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
}

.course-card {
  border: 1px solid #e9ecef;
  border-radius: 8px;
  padding: 20px;
  transition: all 0.3s ease;
}

.course-card:hover {
  border-color: #8B0000;
  box-shadow: 0 2px 8px rgba(139, 0, 0, 0.1);
}

.course-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
}

.course-header h4 {
  margin: 0;
  color: #2c3e50;
  font-size: 1.1rem;
}

.course-info p {
  margin: 0 0 8px 0;
  color: #666;
  font-size: 0.9rem;
}

.course-actions {
  display: flex;
  gap: 10px;
  margin-top: 15px;
}

.progress-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
}

.progress-card {
  padding: 20px;
  border: 1px solid #e9ecef;
  border-radius: 8px;
}

.progress-card h4 {
  margin: 0 0 15px 0;
  color: #2c3e50;
  font-size: 1.1rem;
}

.progress-text {
  text-align: center;
  margin-top: 10px;
  color: #666;
  font-size: 0.9rem;
}

.gpa-chart {
  height: 200px;
  position: relative;
}

.calendar-events {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.event-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.event-card:hover {
  border-color: #8B0000;
  box-shadow: 0 2px 8px rgba(139, 0, 0, 0.1);
}

.event-date {
  text-align: center;
  min-width: 60px;
}

.event-day {
  font-size: 1.5rem;
  font-weight: 700;
  color: #8B0000;
}

.event-month {
  font-size: 0.8rem;
  color: #666;
  text-transform: uppercase;
}

.event-content h4 {
  margin: 0 0 5px 0;
  color: #2c3e50;
  font-size: 1rem;
}

.event-content p {
  margin: 0 0 5px 0;
  color: #666;
  font-size: 0.9rem;
}

.event-time {
  color: #999;
  font-size: 0.8rem;
}

@media (max-width: 768px) {
  .page-header h1 {
    font-size: 2rem;
  }
  
  .academic-summary {
    grid-template-columns: 1fr;
  }
  
  .info-grid {
    grid-template-columns: 1fr;
  }
  
  .courses-grid {
    grid-template-columns: 1fr;
  }
  
  .progress-grid {
    grid-template-columns: 1fr;
  }
  
  .course-header {
    flex-direction: column;
    gap: 10px;
  }
  
  .event-card {
    flex-direction: column;
    text-align: center;
  }
}
</style>
