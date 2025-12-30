import Layout from '../../components/Layout'
import { HomeIcon, BookOpenIcon, ChartBarIcon, ClipboardDocumentCheckIcon, UserGroupIcon } from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/faculty', icon: HomeIcon },
  { name: 'My Courses', href: '/faculty/courses', icon: BookOpenIcon },
  { name: 'Grade Submission', href: '/faculty/grades', icon: ChartBarIcon },
  { name: 'Attendance', href: '/faculty/attendance', icon: ClipboardDocumentCheckIcon },
  { name: 'Students', href: '/faculty/students', icon: UserGroupIcon },
]

export default function FacultyAttendance() {
  return (
    <Layout navigation={navigation} title="Attendance Tracking">
      <div className="space-y-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">Attendance Tracking</h1>
          <p className="mt-1 text-sm text-gray-500">Track and manage student attendance</p>
        </div>

        <div className="bg-white shadow rounded-lg p-6">
          <p className="text-gray-500">Attendance tracking interface coming soon...</p>
        </div>
      </div>
    </Layout>
  )
}

