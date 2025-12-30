import { useQuery } from '@apollo/client'
import Layout from '../../components/Layout'
import { GET_ALL_COURSES } from '../../graphql/queries'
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

export default function StudentCourses() {
  const { loading, error, data } = useQuery(GET_ALL_COURSES)

  // Mock enrolled courses (in real app, this would come from student enrollment data)
  const enrolledCourseIds = ['1', '2', '3']
  const enrolledCourses = data?.allCourses?.filter(course => 
    enrolledCourseIds.includes(course.id)
  ) || []

  return (
    <Layout navigation={navigation} title="My Courses">
      <div className="space-y-6">
        {/* Header */}
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">My Courses</h1>
          <p className="mt-1 text-sm text-gray-500">
            View and manage your enrolled courses
          </p>
        </div>

        {/* Loading State */}
        {loading && (
          <div className="bg-white shadow rounded-lg p-6">
            <div className="animate-pulse space-y-4">
              <div className="h-4 bg-gray-200 rounded w-3/4"></div>
              <div className="h-4 bg-gray-200 rounded w-1/2"></div>
            </div>
          </div>
        )}

        {/* Error State */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <p className="text-red-800">Error loading courses: {error.message}</p>
          </div>
        )}

        {/* Courses Grid */}
        {!loading && !error && (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            {enrolledCourses.length === 0 ? (
              <div className="col-span-2 bg-white shadow rounded-lg p-12 text-center">
                <BookOpenIcon className="mx-auto h-12 w-12 text-gray-400" />
                <h3 className="mt-2 text-sm font-medium text-gray-900">No courses enrolled</h3>
                <p className="mt-1 text-sm text-gray-500">
                  Get started by enrolling in courses.
                </p>
                <div className="mt-6">
                  <a
                    href="/student/enrollment"
                    className="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
                  >
                    Browse Courses
                  </a>
                </div>
              </div>
            ) : (
              enrolledCourses.map((course) => (
                <div key={course.id} className="bg-white shadow rounded-lg overflow-hidden">
                  <div className="p-6">
                    <div className="flex items-center justify-between">
                      <h3 className="text-lg font-semibold text-gray-900">
                        {course.code}
                      </h3>
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-primary-100 text-primary-800">
                        {course.credits} Credits
                      </span>
                    </div>
                    <p className="mt-2 text-sm font-medium text-gray-700">{course.title}</p>
                    <p className="mt-2 text-sm text-gray-500 line-clamp-2">
                      {course.description || 'No description available'}
                    </p>
                    <div className="mt-4 flex items-center text-sm text-gray-500">
                      <span className="mr-4">
                        <strong>Department:</strong> {course.department?.name}
                      </span>
                      <span>
                        <strong>Level:</strong> {course.level}
                      </span>
                    </div>
                  </div>
                  <div className="bg-gray-50 px-6 py-3 flex justify-between items-center">
                    <button className="text-sm font-medium text-primary-600 hover:text-primary-500">
                      View Details
                    </button>
                    <button className="text-sm font-medium text-gray-600 hover:text-gray-500">
                      Course Materials
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        )}

        {/* Course Progress */}
        {enrolledCourses.length > 0 && (
          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Course Progress</h2>
            <div className="space-y-4">
              {enrolledCourses.map((course) => (
                <div key={course.id}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm font-medium text-gray-700">
                      {course.code} - {course.title}
                    </span>
                    <span className="text-sm font-medium text-gray-900">
                      {Math.floor(Math.random() * 30 + 70)}%
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-primary-600 h-2 rounded-full"
                      style={{ width: `${Math.floor(Math.random() * 30 + 70)}%` }}
                    ></div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </Layout>
  )
}

