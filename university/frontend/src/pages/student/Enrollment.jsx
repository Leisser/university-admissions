import { useState } from 'react'
import { useQuery } from '@apollo/client'
import Layout from '../../components/Layout'
import { GET_ALL_COURSES, GET_ALL_DEPARTMENTS } from '../../graphql/queries'
import {
  HomeIcon,
  AcademicCapIcon,
  BookOpenIcon,
  ChartBarIcon,
  CalendarIcon,
  UserIcon,
  MagnifyingGlassIcon,
} from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/student', icon: HomeIcon },
  { name: 'My Courses', href: '/student/courses', icon: BookOpenIcon },
  { name: 'Enrollment', href: '/student/enrollment', icon: AcademicCapIcon },
  { name: 'Grades', href: '/student/grades', icon: ChartBarIcon },
  { name: 'Schedule', href: '/student/schedule', icon: CalendarIcon },
  { name: 'Profile', href: '/student/profile', icon: UserIcon },
]

export default function StudentEnrollment() {
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedDepartment, setSelectedDepartment] = useState('')
  const [selectedLevel, setSelectedLevel] = useState('')

  const { loading: loadingCourses, error: errorCourses, data: coursesData } = useQuery(GET_ALL_COURSES)
  const { loading: loadingDepts, data: deptsData } = useQuery(GET_ALL_DEPARTMENTS)

  const filteredCourses = coursesData?.allCourses?.filter(course => {
    const matchesSearch = course.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         course.code.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesDept = !selectedDepartment || course.department?.id === selectedDepartment
    const matchesLevel = !selectedLevel || course.level.toString() === selectedLevel
    return matchesSearch && matchesDept && matchesLevel
  }) || []

  const handleEnroll = (courseId) => {
    alert(`Enrolling in course ${courseId}. This would call a GraphQL mutation in production.`)
  }

  return (
    <Layout navigation={navigation} title="Course Enrollment">
      <div className="space-y-6">
        {/* Header */}
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">Course Enrollment</h1>
          <p className="mt-1 text-sm text-gray-500">
            Browse and enroll in available courses
          </p>
        </div>

        {/* Filters */}
        <div className="bg-white shadow rounded-lg p-6">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
            <div className="md:col-span-2">
              <label htmlFor="search" className="block text-sm font-medium text-gray-700 mb-1">
                Search Courses
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <MagnifyingGlassIcon className="h-5 w-5 text-gray-400" />
                </div>
                <input
                  type="text"
                  id="search"
                  className="input-field pl-10"
                  placeholder="Search by course name or code..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
              </div>
            </div>
            <div>
              <label htmlFor="department" className="block text-sm font-medium text-gray-700 mb-1">
                Department
              </label>
              <select
                id="department"
                className="input-field"
                value={selectedDepartment}
                onChange={(e) => setSelectedDepartment(e.target.value)}
              >
                <option value="">All Departments</option>
                {deptsData?.allDepartments?.map(dept => (
                  <option key={dept.id} value={dept.id}>{dept.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label htmlFor="level" className="block text-sm font-medium text-gray-700 mb-1">
                Level
              </label>
              <select
                id="level"
                className="input-field"
                value={selectedLevel}
                onChange={(e) => setSelectedLevel(e.target.value)}
              >
                <option value="">All Levels</option>
                <option value="100">100</option>
                <option value="200">200</option>
                <option value="300">300</option>
                <option value="400">400</option>
              </select>
            </div>
          </div>
        </div>

        {/* Courses List */}
        {loadingCourses ? (
          <div className="bg-white shadow rounded-lg p-6">
            <p className="text-gray-500">Loading courses...</p>
          </div>
        ) : errorCourses ? (
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <p className="text-red-800">Error loading courses: {errorCourses.message}</p>
          </div>
        ) : (
          <div className="bg-white shadow rounded-lg overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-200">
              <h2 className="text-lg font-semibold text-gray-900">
                Available Courses ({filteredCourses.length})
              </h2>
            </div>
            <ul className="divide-y divide-gray-200">
              {filteredCourses.map((course) => (
                <li key={course.id} className="p-6 hover:bg-gray-50">
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-3">
                        <h3 className="text-lg font-semibold text-gray-900">{course.code}</h3>
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-primary-100 text-primary-800">
                          {course.credits} Credits
                        </span>
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800">
                          Level {course.level}
                        </span>
                      </div>
                      <p className="mt-1 text-sm font-medium text-gray-700">{course.title}</p>
                      <p className="mt-1 text-sm text-gray-500">{course.description || 'No description available'}</p>
                      <div className="mt-2 flex items-center gap-4 text-sm text-gray-500">
                        <span><strong>Department:</strong> {course.department?.name}</span>
                        <span><strong>School:</strong> {course.department?.school?.name}</span>
                      </div>
                    </div>
                    <button
                      onClick={() => handleEnroll(course.id)}
                      className="ml-4 btn-primary"
                    >
                      Enroll
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </Layout>
  )
}

