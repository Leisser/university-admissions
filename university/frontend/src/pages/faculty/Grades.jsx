import Layout from '../../components/Layout'
import { HomeIcon, BookOpenIcon, ChartBarIcon, ClipboardDocumentCheckIcon, UserGroupIcon } from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/faculty', icon: HomeIcon },
  { name: 'My Courses', href: '/faculty/courses', icon: BookOpenIcon },
  { name: 'Grade Submission', href: '/faculty/grades', icon: ChartBarIcon },
  { name: 'Attendance', href: '/faculty/attendance', icon: ClipboardDocumentCheckIcon },
  { name: 'Students', href: '/faculty/students', icon: UserGroupIcon },
]

export default function FacultyGrades() {
  return (
    <Layout navigation={navigation} title="Grade Submission">
      <div className="space-y-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">Grade Submission</h1>
          <p className="mt-1 text-sm text-gray-500">Submit and manage student grades</p>
        </div>

        <div className="bg-white shadow rounded-lg p-6">
          <p className="text-gray-500">Grade submission interface coming soon...</p>
        </div>
      </div>
    </Layout>
  )
}

