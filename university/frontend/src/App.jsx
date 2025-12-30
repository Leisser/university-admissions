import { Routes, Route, Navigate } from 'react-router-dom'
import { authService } from './lib/auth'

// Auth
import Login from './pages/auth/Login'

// Student Portal
import StudentDashboard from './pages/student/Dashboard'
import StudentCourses from './pages/student/Courses'
import StudentEnrollment from './pages/student/Enrollment'
import StudentGrades from './pages/student/Grades'
import StudentSchedule from './pages/student/Schedule'
import StudentProfile from './pages/student/Profile'

// Faculty Portal
import FacultyDashboard from './pages/faculty/Dashboard'
import FacultyCourses from './pages/faculty/Courses'
import FacultyGrades from './pages/faculty/Grades'
import FacultyAttendance from './pages/faculty/Attendance'
import FacultyStudents from './pages/faculty/Students'

// Admin Dashboard
import AdminDashboard from './pages/admin/Dashboard'
import AdminUsers from './pages/admin/Users'
import AdminCourses from './pages/admin/Courses'
import AdminDepartments from './pages/admin/Departments'
import AdminSchools from './pages/admin/Schools'
import AdminAnalytics from './pages/admin/Analytics'

// Protected Route Component
function ProtectedRoute({ children, allowedRoles = [] }) {
  const isAuth = authService.isAuthenticated()
  const user = authService.getUser()

  if (!isAuth) {
    return <Navigate to="/login" replace />
  }

  if (allowedRoles.length > 0 && !allowedRoles.includes(user?.role)) {
    return <Navigate to="/unauthorized" replace />
  }

  return children
}

function App() {
  return (
    <Routes>
      {/* Public Routes */}
      <Route path="/login" element={<Login />} />
      
      {/* Student Portal */}
      <Route path="/student" element={
        <ProtectedRoute allowedRoles={['student']}>
          <StudentDashboard />
        </ProtectedRoute>
      } />
      <Route path="/student/courses" element={
        <ProtectedRoute allowedRoles={['student']}>
          <StudentCourses />
        </ProtectedRoute>
      } />
      <Route path="/student/enrollment" element={
        <ProtectedRoute allowedRoles={['student']}>
          <StudentEnrollment />
        </ProtectedRoute>
      } />
      <Route path="/student/grades" element={
        <ProtectedRoute allowedRoles={['student']}>
          <StudentGrades />
        </ProtectedRoute>
      } />
      <Route path="/student/schedule" element={
        <ProtectedRoute allowedRoles={['student']}>
          <StudentSchedule />
        </ProtectedRoute>
      } />
      <Route path="/student/profile" element={
        <ProtectedRoute allowedRoles={['student']}>
          <StudentProfile />
        </ProtectedRoute>
      } />

      {/* Faculty Portal */}
      <Route path="/faculty" element={
        <ProtectedRoute allowedRoles={['faculty', 'staff']}>
          <FacultyDashboard />
        </ProtectedRoute>
      } />
      <Route path="/faculty/courses" element={
        <ProtectedRoute allowedRoles={['faculty', 'staff']}>
          <FacultyCourses />
        </ProtectedRoute>
      } />
      <Route path="/faculty/grades" element={
        <ProtectedRoute allowedRoles={['faculty', 'staff']}>
          <FacultyGrades />
        </ProtectedRoute>
      } />
      <Route path="/faculty/attendance" element={
        <ProtectedRoute allowedRoles={['faculty', 'staff']}>
          <FacultyAttendance />
        </ProtectedRoute>
      } />
      <Route path="/faculty/students" element={
        <ProtectedRoute allowedRoles={['faculty', 'staff']}>
          <FacultyStudents />
        </ProtectedRoute>
      } />

      {/* Admin Dashboard */}
      <Route path="/admin" element={
        <ProtectedRoute allowedRoles={['staff', 'admin']}>
          <AdminDashboard />
        </ProtectedRoute>
      } />
      <Route path="/admin/users" element={
        <ProtectedRoute allowedRoles={['staff', 'admin']}>
          <AdminUsers />
        </ProtectedRoute>
      } />
      <Route path="/admin/courses" element={
        <ProtectedRoute allowedRoles={['staff', 'admin']}>
          <AdminCourses />
        </ProtectedRoute>
      } />
      <Route path="/admin/departments" element={
        <ProtectedRoute allowedRoles={['staff', 'admin']}>
          <AdminDepartments />
        </ProtectedRoute>
      } />
      <Route path="/admin/schools" element={
        <ProtectedRoute allowedRoles={['staff', 'admin']}>
          <AdminSchools />
        </ProtectedRoute>
      } />
      <Route path="/admin/analytics" element={
        <ProtectedRoute allowedRoles={['staff', 'admin']}>
          <AdminAnalytics />
        </ProtectedRoute>
      } />

      {/* Default Route */}
      <Route path="/" element={<Navigate to="/login" replace />} />
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  )
}

export default App

