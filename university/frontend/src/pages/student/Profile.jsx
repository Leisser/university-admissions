import Layout from '../../components/Layout'
import { HomeIcon, AcademicCapIcon, BookOpenIcon, ChartBarIcon, CalendarIcon, UserIcon } from '@heroicons/react/24/outline'
import { authService } from '../../lib/auth'

const navigation = [
  { name: 'Dashboard', href: '/student', icon: HomeIcon },
  { name: 'My Courses', href: '/student/courses', icon: BookOpenIcon },
  { name: 'Enrollment', href: '/student/enrollment', icon: AcademicCapIcon },
  { name: 'Grades', href: '/student/grades', icon: ChartBarIcon },
  { name: 'Schedule', href: '/student/schedule', icon: CalendarIcon },
  { name: 'Profile', href: '/student/profile', icon: UserIcon },
]

export default function StudentProfile() {
  const user = authService.getUser()

  return (
    <Layout navigation={navigation} title="My Profile">
      <div className="space-y-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">My Profile</h1>
          <p className="mt-1 text-sm text-gray-500">Manage your personal information</p>
        </div>

        <div className="bg-white shadow rounded-lg p-6">
          <div className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700">Email</label>
              <p className="mt-1 text-sm text-gray-900">{user?.email || 'Not available'}</p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Student ID</label>
              <p className="mt-1 text-sm text-gray-900">STU-{user?.id || '000000'}</p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Role</label>
              <p className="mt-1 text-sm text-gray-900 capitalize">{user?.role || 'Student'}</p>
            </div>
            <div className="pt-4">
              <button className="btn-primary">Edit Profile</button>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}

