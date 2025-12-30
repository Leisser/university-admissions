import Layout from '../../components/Layout'
import { HomeIcon, BookOpenIcon, ChartBarIcon, ClipboardDocumentCheckIcon, UserGroupIcon } from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/faculty', icon: HomeIcon },
  { name: 'My Courses', href: '/faculty/courses', icon: BookOpenIcon },
  { name: 'Grade Submission', href: '/faculty/grades', icon: ChartBarIcon },
  { name: 'Attendance', href: '/faculty/attendance', icon: ClipboardDocumentCheckIcon },
  { name: 'Students', href: '/faculty/students', icon: UserGroupIcon },
]

const stats = [
  { name: 'Courses Teaching', value: '4', change: '+1', changeType: 'positive' },
  { name: 'Total Students', value: '120', change: '+15', changeType: 'positive' },
  { name: 'Pending Grades', value: '8', change: '-5', changeType: 'positive' },
  { name: 'Avg Attendance', value: '92%', change: '+3%', changeType: 'positive' },
]

export default function FacultyDashboard() {
  return (
    <Layout navigation={navigation} title="Faculty Dashboard">
      <div className="space-y-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">Welcome, Professor!</h1>
          <p className="mt-1 text-sm text-gray-500">Here's an overview of your teaching activities</p>
        </div>

        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {stats.map((stat) => (
            <div key={stat.name} className="bg-white shadow rounded-lg p-6">
              <dt className="text-sm font-medium text-gray-500 truncate">{stat.name}</dt>
              <dd className="mt-1 flex items-baseline justify-between">
                <div className="flex items-baseline text-2xl font-semibold text-gray-900">
                  {stat.value}
                </div>
                <div className={`inline-flex items-baseline px-2.5 py-0.5 rounded-full text-sm font-medium ${
                  stat.changeType === 'positive' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                }`}>
                  {stat.change}
                </div>
              </dd>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Today's Classes</h2>
            <div className="space-y-3">
              <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-900">CS 101 - Section A</p>
                  <p className="text-sm text-gray-500">Room: A-201 • 30 students</p>
                </div>
                <span className="text-sm font-medium text-primary-600">9:00 AM</span>
              </div>
              <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-900">CS 301 - Advanced Programming</p>
                  <p className="text-sm text-gray-500">Room: B-105 • 25 students</p>
                </div>
                <span className="text-sm font-medium text-primary-600">2:00 PM</span>
              </div>
            </div>
          </div>

          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Pending Tasks</h2>
            <div className="space-y-3">
              <div className="flex items-center justify-between p-3 bg-yellow-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-900">Grade Midterm Exams</p>
                  <p className="text-sm text-gray-500">CS 101 - 30 submissions</p>
                </div>
                <span className="text-xs font-medium text-yellow-800">Due in 2 days</span>
              </div>
              <div className="flex items-center justify-between p-3 bg-yellow-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-900">Submit Final Grades</p>
                  <p className="text-sm text-gray-500">CS 201 - End of term</p>
                </div>
                <span className="text-xs font-medium text-yellow-800">Due in 5 days</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}

