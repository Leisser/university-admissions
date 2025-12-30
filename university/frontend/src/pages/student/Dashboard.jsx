import { useQuery } from '@apollo/client'
import Layout from '../../components/Layout'
import { GET_CURRENT_TERM } from '../../graphql/queries'
import {
  HomeIcon,
  AcademicCapIcon,
  BookOpenIcon,
  ChartBarIcon,
  CalendarIcon,
  UserIcon,
} from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/student', icon: HomeIcon },
  { name: 'My Courses', href: '/student/courses', icon: BookOpenIcon },
  { name: 'Enrollment', href: '/student/enrollment', icon: AcademicCapIcon },
  { name: 'Grades', href: '/student/grades', icon: ChartBarIcon },
  { name: 'Schedule', href: '/student/schedule', icon: CalendarIcon },
  { name: 'Profile', href: '/student/profile', icon: UserIcon },
]

const stats = [
  { name: 'Enrolled Courses', value: '6', change: '+2', changeType: 'positive' },
  { name: 'Current GPA', value: '3.75', change: '+0.15', changeType: 'positive' },
  { name: 'Credits Earned', value: '45', change: '+12', changeType: 'positive' },
  { name: 'Attendance', value: '94%', change: '-2%', changeType: 'negative' },
]

export default function StudentDashboard() {
  const { loading, error, data } = useQuery(GET_CURRENT_TERM)

  return (
    <Layout navigation={navigation} title="Student Dashboard">
      <div className="space-y-6">
        {/* Welcome Section */}
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">Welcome Back!</h1>
          <p className="mt-1 text-sm text-gray-500">
            Here's what's happening with your academic journey today.
          </p>
        </div>

        {/* Current Term Info */}
        {loading ? (
          <div className="bg-white shadow rounded-lg p-6">
            <p className="text-gray-500">Loading term information...</p>
          </div>
        ) : error ? (
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <p className="text-red-800">Error loading term information</p>
          </div>
        ) : data?.currentAcademicTerm ? (
          <div className="bg-primary-50 border border-primary-200 rounded-lg p-6">
            <h2 className="text-lg font-semibold text-primary-900">
              Current Term: {data.currentAcademicTerm.name}
            </h2>
            <p className="mt-1 text-sm text-primary-700">
              {data.currentAcademicTerm.termType} • {data.currentAcademicTerm.academicYear.name}
            </p>
            <p className="mt-2 text-sm text-primary-600">
              {new Date(data.currentAcademicTerm.startDate).toLocaleDateString()} -{' '}
              {new Date(data.currentAcademicTerm.endDate).toLocaleDateString()}
            </p>
          </div>
        ) : null}

        {/* Stats Grid */}
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {stats.map((stat) => (
            <div key={stat.name} className="bg-white shadow rounded-lg p-6">
              <dt className="text-sm font-medium text-gray-500 truncate">{stat.name}</dt>
              <dd className="mt-1 flex items-baseline justify-between">
                <div className="flex items-baseline text-2xl font-semibold text-gray-900">
                  {stat.value}
                </div>
                <div
                  className={`
                    inline-flex items-baseline px-2.5 py-0.5 rounded-full text-sm font-medium
                    ${stat.changeType === 'positive'
                      ? 'bg-green-100 text-green-800'
                      : 'bg-red-100 text-red-800'
                    }
                  `}
                >
                  {stat.change}
                </div>
              </dd>
            </div>
          ))}
        </div>

        {/* Quick Actions */}
        <div className="bg-white shadow rounded-lg p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <a
              href="/student/enrollment"
              className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
            >
              <AcademicCapIcon className="h-8 w-8 text-primary-600 mr-3" />
              <div>
                <p className="font-medium text-gray-900">Enroll in Courses</p>
                <p className="text-sm text-gray-500">Browse and register</p>
              </div>
            </a>
            <a
              href="/student/grades"
              className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
            >
              <ChartBarIcon className="h-8 w-8 text-primary-600 mr-3" />
              <div>
                <p className="font-medium text-gray-900">View Grades</p>
                <p className="text-sm text-gray-500">Check your progress</p>
              </div>
            </a>
            <a
              href="/student/schedule"
              className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
            >
              <CalendarIcon className="h-8 w-8 text-primary-600 mr-3" />
              <div>
                <p className="font-medium text-gray-900">Class Schedule</p>
                <p className="text-sm text-gray-500">View your timetable</p>
              </div>
            </a>
          </div>
        </div>

        {/* Upcoming Classes */}
        <div className="bg-white shadow rounded-lg p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Today's Classes</h2>
          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div>
                <p className="font-medium text-gray-900">CS 101 - Introduction to Programming</p>
                <p className="text-sm text-gray-500">Room: Building A, 201</p>
              </div>
              <span className="text-sm font-medium text-primary-600">9:00 AM - 10:30 AM</span>
            </div>
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div>
                <p className="font-medium text-gray-900">MATH 201 - Calculus II</p>
                <p className="text-sm text-gray-500">Room: Building B, 105</p>
              </div>
              <span className="text-sm font-medium text-primary-600">11:00 AM - 12:30 PM</span>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}

